"""LLM restrict: one LLM call pins knobs and narrows ranges, then plain OpenTuner searches that
reduced space. One command, one run folder.

    1. context   objective, workload, system snapshot, the searchable knobs (domain, default, note),
                 forbidden combinations, optional perf profile and raw trials.jsonl of earlier runs
    2. LLM call  one call with a JSON schema (structured output): knobs to pin to one value, and
                 narrower ranges / value subsets for knobs that stay in the search.
                 --llm claude: isolated `claude -p` (Claude Code headless, subscription login) in an
                   empty temp dir with no tools, no CLAUDE.md, memory, skills, plugins or MCP, and our
                   system prompt replacing Claude Code's, so it sees only the context below.
                 --llm gemini: Gemini API (google-genai SDK), key from $GEMINI_API_KEY or
                   ~/.config/gemini/api_key.
    3. validate  every value inside the knob's domain, no knob both pinned and narrowed
    4. tune      run_opentune_base.py --space <this folder>/space.json --out <this folder>, with every
                 argument this script does not know (--baseline, --stop-after, ...) passed through

    python run_with_llm.py --objective throughput --llm claude --baseline runs/<baseline>/summary.json --stop-after 1800 --timeout 300
    python run_with_llm.py --objective throughput --llm gemini --space-only     # LLM call only, no tuning
    python run_with_llm.py --objective latency --history runs/<opentune run>/trials.jsonl ...
    python run_with_llm.py --objective throughput --context-only > context.json   # prompt only, no LLM call
    python run_with_llm.py --objective throughput --llm claude --warmup-frac 0.2 --budget-s 1800 ...
        mid-run restrict: plain OpenTuner for 20% of the budget (warmup/, incl. the baseline), then the
        LLM call with that trials.jsonl as history, then OpenTuner on the new space (seeded with the
        warm-up's best config) until the budget is used. One trials.jsonl / progress.png for the whole
        run; --budget-s is the total tuning time (warm-up + LLM call + phase 2), baseline not included.

Output: runs/<timestamp>_llama-<model>_<platform>_llm-restrict[-<N>iter]-<claude|gemini>_<objective>[-system]/
    request.json    the request exactly as sent (claude: argv + stdin; gemini: model, config, contents)
    response.json   the full raw response (answer incl. the reason per knob, token usage)
    space.json      {"fixed": {knob: value}, "ranges": {knob: {"min", "max"} | {"values"}},
                     "source": {"llm", "requested_model", "model", "wall_s", "api_s", "input_tokens",
                                "output_tokens" (incl. thinking), "thinking_tokens", "cost_usd"}}
    llm_restrict.md pinned / narrowed knobs with the LLM's reason for each, LLM time, tokens
    + the OpenTuner files (meta.json, trials.jsonl, REPORT.md, progress.png, best_config.json)
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time
from dataclasses import asdict
from pathlib import Path

from run_opentune_base import OBJECTIVE_DOC, OBJECTIVES
from test_helper_functions import knobs as K
from test_helper_functions import report as R
from test_helper_functions import system
from test_helper_functions.cli import dump, workload_args, workload_from

MODELS = {"claude": "claude-opus-5-5", "gemini": "gemini-3.6-flash"}     # default per --llm (3.7/3.8-flash: 503 overloaded on the free tier, 2026-11-20)
EFFORT = "high"                                                         # claude only

SOFTWARE = ("llama.cpp `llama bench`: LLM inference benchmark; each evaluation runs prompt processing "
            "(n_prompt tokens) and token generation (n_gen tokens), reps times")

PROMPTS = Path(__file__).with_name("prompts")      # system prompts; my-prompt.txt is the default
DEFAULT_PROMPT = PROMPTS / "my-prompt.txt"          # alternative: p2-disasters.txt (see runs/prompt-tests/RESULTS.md)


def build_context(a, wl, reg, space):
    history = [{"file": f, "trials_jsonl": Path(f).read_text()} for f in a.history]
    return {
        "objective": f"{a.objective}: {OBJECTIVE_DOC[a.objective].format(w=a.weight)}",
        "workload": {"software": SOFTWARE, **asdict(wl)},
        "system": system.snapshot(reg),
        "knobs": [{**asdict(k), "domain": k.domain()} for k in space.values()],
        "forbidden_combinations": list(K.CONSTRAINTS),
        "profile": Path(a.profile).read_text() if a.profile else None,
        "previous_runs": history,
    }


def schema(space):
    names = list(space)
    ints = [n for n, k in space.items() if k.type in ("int", "pow2")]
    enums = [n for n, k in space.items() if k.type == "enum"]

    def entries(knob_names, fields):
        props = {"knob": {"type": "string", "enum": knob_names}, **fields, "reason": {"type": "string"}}
        return {"type": "array", "items": {"type": "object", "properties": props,
                                           "required": list(props), "additionalProperties": False}}
    return {"type": "object",
            "properties": {
                "fixed": entries(names, {"value": {"type": "string"}}),
                "narrowed_int": entries(ints, {"min": {"type": "integer"}, "max": {"type": "integer"}}),
                "narrowed_enum": entries(enums, {"values": {"type": "array", "items": {"type": "string"}}}),
            },
            "required": ["fixed", "narrowed_int", "narrowed_enum"], "additionalProperties": False}


def to_space(answer, space):
    """LLM answer -> space file dict. Raises ValueError listing every invalid entry."""
    errs, fixed, ranges = [], {}, {}
    for e in answer["fixed"]:
        k, v = space[e["knob"]], e["value"].strip()
        if k.type == "bool":
            v = v.lower()
            if v not in ("true", "false"):
                errs.append(f"{k.name}: bool value {v!r}")
            fixed[k.name] = v == "true"
        elif k.type in ("int", "pow2"):
            if not v.lstrip("-").isdigit() or not k.min <= int(v) <= k.max \
                    or (k.type == "pow2" and int(v) & (int(v) - 1)):
                errs.append(f"{k.name}: {v!r} not in {k.domain()}")
            else:
                fixed[k.name] = int(v)
        elif v not in k.values:
            errs.append(f"{k.name}: {v!r} not in {k.values}")
        else:
            fixed[k.name] = v
    for e in answer["narrowed_int"]:
        k = space[e["knob"]]
        if not k.min <= e["min"] <= e["max"] <= k.max:
            errs.append(f"{k.name}: range {e['min']}..{e['max']} not inside {k.domain()}")
        ranges[k.name] = {"min": e["min"], "max": e["max"]}
    for e in answer["narrowed_enum"]:
        k = space[e["knob"]]
        if not e["values"] or set(e["values"]) - set(k.values):
            errs.append(f"{k.name}: values {e['values']} not a non-empty subset of {k.values}")
        ranges[k.name] = {"values": e["values"]}
    names = [e["knob"] for lst in answer.values() for e in lst]
    errs += [f"{n}: listed more than once" for n in sorted({n for n in names if names.count(n) > 1})]
    if errs:
        raise ValueError("invalid LLM answer:\n  " + "\n  ".join(errs))
    return {"fixed": fixed, "ranges": ranges}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    workload_args(p)
    p.add_argument("--objective", choices=OBJECTIVES, default="throughput")
    p.add_argument("--weight", type=float, default=0.5, help="throughput weight for 'weighted'")
    p.add_argument("--allow-system", action="store_true", help="system knobs are part of the space too")
    p.add_argument("--history", action="append", default=[], metavar="TRIALS_JSONL",
                   help="raw trials.jsonl of an earlier OpenTuner run to include (repeatable)")
    p.add_argument("--profile", help="text file (e.g. perf-stat REPORT.md) to include as context")
    p.add_argument("--llm", choices=MODELS, default="claude")
    p.add_argument("--llm-model", help="model name (default: %s)" % MODELS)
    p.add_argument("--prompt", default=str(DEFAULT_PROMPT),
                   help="system prompt file (default: prompts/my-prompt.txt; alternative: prompts/p2-disasters.txt)")
    p.add_argument("--space-only", action="store_true", help="LLM call only: write space.json, do not tune")
    p.add_argument("--warmup-frac", type=float, help="mid-run restrict: plain OpenTuner for this fraction of --budget-s first")
    p.add_argument("--budget-s", type=float, help="total tuning time in s (incl. warm-up and LLM call, not the baseline)")
    p.add_argument("--context-only", action="store_true", help="print the user message and exit (no API call)")
    a, tuner_args = p.parse_known_args()        # unknown args (--baseline, --stop-after, ...) go to the tuner

    wl = workload_from(a)
    reg = K.load(a.platform)
    system_prompt = Path(a.prompt).read_text().strip()
    # the same knobs run_opentune_base.py searches without a space file
    space = {n: k for n, k in reg.items() if k.enabled and (a.allow_system or k.layer not in K.SYSTEM_LAYERS)}
    if a.context_only:
        print(json.dumps(build_context(a, wl, reg, space), indent=1, default=str))
        return

    if a.warmup_frac and not (a.budget_s and 0 < a.warmup_frac < 1):
        p.error("--warmup-frac needs --budget-s and must be between 0 and 1")
    kind = f"llm-restrict-{round(a.warmup_frac * 100)}pct-{a.llm}" if a.warmup_frac else f"llm-restrict-{a.llm}"
    out = R.run_dir(wl.model, a.platform, kind, a.objective + ("-system" if a.allow_system else ""))
    tuner = [sys.executable, str(Path(__file__).with_name("run_opentune_base.py")), "--platform", a.platform,
             *(["--model", a.model] if a.model else []), "-p", str(a.n_prompt), "-n", str(a.n_gen),
             "-d", str(a.n_depth), "--reps", str(a.reps), "--delay", str(a.delay), "--timeout", str(a.timeout),
             "--objective", a.objective, "--weight", str(a.weight), *(["--allow-system"] if a.allow_system else []),
             *tuner_args]
    warmup, warmup_recs = out / "warmup", []
    if a.warmup_frac and not a.space_only:
        warmup.mkdir()
        argv = tuner + ["--out", str(warmup), "--budget-s", str(round(a.warmup_frac * a.budget_s))]
        print("[llm-restrict] warm-up: " + " ".join(argv[1:]), flush=True)
        subprocess.run(argv, check=True)
        warmup_recs = [json.loads(l) for l in (warmup / "trials.jsonl").read_text().splitlines() if l.strip()]
        a.history.append(str(warmup / "trials.jsonl"))
    user = json.dumps(build_context(a, wl, reg, space), indent=1, default=str)

    model = a.llm_model or MODELS[a.llm]
    print(f"[llm-restrict] {len(space)} knobs, {len(a.history)} history file(s), "
          f"{len(user) // 1000} kB context -> {a.llm} {model} ...", flush=True)
    t0, retry_wait_s = time.monotonic(), 0.0
    if a.llm == "claude":
        # Isolated one-shot call: fresh empty dir outside the project, our system prompt replaces Claude
        # Code's, no tools / CLAUDE.md / memory / skills / plugins / MCP, prompt on stdin.
        argv = ["claude", "-p", "--model", model, "--effort", EFFORT, "--system-prompt", system_prompt,
                "--json-schema", json.dumps(schema(space)), "--output-format", "json",
                "--tools", "", "--safe-mode", "--strict-mcp-config", "--no-session-persistence"]
        with tempfile.TemporaryDirectory(prefix="llm-restrict-") as sandbox:
            proc = subprocess.run(argv, input=user, capture_output=True, text=True, cwd=sandbox, timeout=1800)
        request, raw = {"argv": argv, "stdin": user}, proc.stdout + proc.stderr
        resp = json.loads(proc.stdout) if proc.returncode == 0 else {}
        answer = None if resp.get("is_error", True) else resp.get("structured_output")
        if answer:
            u = resp["usage"]
            usage = {"model": ", ".join(resp["modelUsage"]), "api_s": resp["duration_api_ms"] / 1000,
                     "input_tokens": u["input_tokens"] + u["cache_read_input_tokens"] + u["cache_creation_input_tokens"],
                     "output_tokens": u["output_tokens"],
                     "thinking_tokens": u.get("output_tokens_details", {}).get("thinking_tokens"),
                     "cost_usd": resp["total_cost_usd"]}   # API list price; billed to the subscription instead
    else:
        from google import genai
        from google.genai import types
        key = os.environ.get("GEMINI_API_KEY") or (Path.home() / ".config/gemini/api_key").read_text().strip()
        config = {"system_instruction": system_prompt, "response_mime_type": "application/json",
                  "response_json_schema": schema(space)}
        request = {"model": model, "config": config, "contents": user}
        from google.genai import errors
        # keep a reference (an unreferenced client is closed mid-retry); 3 min per request, else one can hang forever
        client = genai.Client(api_key=key, http_options=types.HttpOptions(timeout=180_000))
        # free tier: 503 (overloaded) and 429 (per-minute limit) are common. Only the successful attempt
        # counts as LLM time (and against the tuning budget); the waiting before it is logged separately.
        for attempt in range(1, 11):
            t0 = time.monotonic()
            try:
                resp = client.models.generate_content(
                    model=model, contents=user, config=types.GenerateContentConfig(**config))
                break
            except Exception as e:                      # 5xx, 429, timeouts, network errors: retry
                code = getattr(e, "code", type(e).__name__)
                if attempt == 10 or (isinstance(e, errors.ClientError) and e.code != 429):
                    raise
                print(f"[llm-restrict] gemini {code}, retry {attempt}/9 in 120 s", flush=True)
                time.sleep(120)
                retry_wait_s += time.monotonic() - t0
        raw = resp.model_dump_json(indent=1)
        answer = json.loads(resp.text) if resp.text else None
        um = resp.usage_metadata
        usage = {"model": resp.model_version, "api_s": None, "input_tokens": um.prompt_token_count,
                 "output_tokens": (um.candidates_token_count or 0) + (um.thoughts_token_count or 0),
                 "thinking_tokens": um.thoughts_token_count, "cost_usd": 0.0}   # free tier
    llm_s = time.monotonic() - t0

    dump(out / "request.json", request)
    (out / "response.json").write_text(raw)
    if not answer:
        raise SystemExit(f"[llm-restrict] no answer from {a.llm}; see {out / 'response.json'}")
    llm_call = {"llm": a.llm, "requested_model": model, **usage, "wall_s": round(llm_s, 1),
                "llm_retry_wait_s": round(retry_wait_s, 1)}      # not in wall_s, not in the tuning budget
    warmup_s = warmup_recs[-1]["elapsed_s"] if warmup_recs else 0.0
    if warmup_recs:
        llm_call.update(warmup_frac=a.warmup_frac, warmup_evals=len(warmup_recs), warmup_s=warmup_s)
    space_file = {**to_space(answer, space), "source": llm_call}
    if (warmup / "best_config.json").exists():      # phase 2 starts from the warm-up's best config
        space_file["seeds"] = [json.loads((warmup / "best_config.json").read_text())]
    dump(out / "space.json", space_file)

    lines = [f"# {out.name}", "", f"**{R.RUN_TYPES['llm-restrict']}**", "",
             f"- objective: `{a.objective}`; system knobs in the space: {'yes' if a.allow_system else 'no'}",
             f"- LLM: {a.llm}, requested {model}" + (f" (effort {EFFORT}, via `claude -p`)" if a.llm == "claude" else "")
             + f", answered by {usage['model']}",
             f"- LLM wall time: {llm_s:.1f} s (+{retry_wait_s:.0f} s waiting on failed attempts, not counted); tokens: {usage['input_tokens']} in, {usage['output_tokens']} out "
             f"(of which {usage['thinking_tokens']} thinking); cost: ${usage['cost_usd']:.4f}"
             + (" (API list price; billed to the Claude subscription)" if a.llm == "claude" else " (free tier)"),
             f"- history: {', '.join(a.history) or 'none'}; profile: {a.profile or 'none'}",
             f"- system prompt: {a.prompt} (exact text in request.json)",
             "", "## Pinned", "", "| knob | default | value | reason |", "|---|---|---|---|"]
    lines += [f"| {e['knob']} | {space[e['knob']].default} | {space_file['fixed'][e['knob']]} | {e['reason']} |"
              for e in answer["fixed"]]
    lines += ["", "## Narrowed", "", "| knob | full domain | new | reason |", "|---|---|---|---|"]
    for e in answer["narrowed_int"] + answer["narrowed_enum"]:
        new = e["values"] if "values" in e else f"{e['min']}..{e['max']}"
        lines.append(f"| {e['knob']} | {space[e['knob']].domain()} | {new} | {e['reason']} |")
    untouched = set(space) - set(space_file["fixed"]) - set(space_file["ranges"])
    lines += ["", f"## Unchanged (full range): {', '.join(sorted(untouched)) or 'none'}"]
    R.write(out / "llm_restrict.md", lines)
    print(f"[llm-restrict] {llm_s:.1f} s, {len(space_file['fixed'])} pinned, {len(space_file['ranges'])} narrowed"
          f" -> {out / 'llm_restrict.md'}", flush=True)
    if a.space_only:
        return
    if a.budget_s and warmup_s + llm_s >= a.budget_s:
        raise SystemExit(f"[llm-restrict] no budget left after warm-up + LLM call ({warmup_s + llm_s:.0f} s)")
    # the LLM call (and the warm-up) count toward the budget: elapsed_s of phase 2 starts after them
    argv = tuner + ["--space", str(out / "space.json"), "--out", str(out), "--time-offset", str(round(warmup_s + llm_s, 1)),
                    *(["--budget-s", str(a.budget_s)] if a.budget_s else [])]
    if warmup_recs:                                   # one continuous trials.jsonl, same baseline as the warm-up
        shutil.copy(warmup / "trials.jsonl", out / "trials.jsonl")
        argv += ["--eval-offset", str(len(warmup_recs)),
                 *(["--baseline", str(warmup / "baseline.json")] if (warmup / "baseline.json").exists() else [])]
    print("[llm-restrict] tuning: " + " ".join(argv[1:]), flush=True)
    sys.exit(subprocess.run(argv).returncode)


if __name__ == "__main__":
    main()
