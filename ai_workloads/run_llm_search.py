"""LLM search: an LLM as one more search technique inside OpenTuner's bandit ensemble.

The ensemble is OpenTuner's default (AUCBanditMetaTechniqueA: DifferentialEvolutionAlt,
UniformGreedyMutation, NormalGreedyMutation, RandomNelderMead) plus LLMSearch. The bandit gives the LLM
turns the same way it gives them to the others (more turns when its configs improve the score).
Each turn is one LLM call that returns exactly one configuration (OpenTuner's
desired_configuration() interface, no batching).

Per call the LLM sees: objective, workload, system snapshot, the parameter space (same context as
run_with_llm.py), the best configuration so far, and every configuration tried so far (changes vs
default, score, one-line failure reason if it failed). The call blocks the search, so its time counts
against the budget; waiting on failed attempts (Gemini 503/429) does not.

    python run_llm_search.py --platform windows --model <gguf> --objective throughput --llm claude \
        --timeout 300 --budget-s 1800 --stop-after 3600
    (every run_opentune_base.py argument works; the in-run baseline is measured first, as there)

Output: runs/<timestamp>_llama-<model>_<platform>_llm-search-<claude|gemini>_<objective>/
    the usual OpenTuner files (trials.jsonl: requestor "LLMSearch" marks the LLM's configs), plus
    llm_calls.jsonl   one line per LLM call: eval it fed, time, retry wait, tokens, proposed changes,
                      reason, values that were out of domain (replaced by the best config's value)
    llm_calls/        exact request and raw response of every call
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path
from types import SimpleNamespace

from opentuner.search import differentialevolution, evolutionarytechniques, simplextechniques
from opentuner.search.bandittechniques import AUCBanditMetaTechnique
from opentuner.search.technique import SearchTechnique, register

import run_opentune_base as B
from run_with_llm import build_context
from test_helper_functions import report as R

MODELS = {"claude": "claude-opus-5-5", "gemini": "gemini-3.6-flash"}
EFFORT = "high"                                     # claude only
PROMPT = Path(__file__).with_name("prompts") / "search.txt"


def llm_call(llm, model, system_prompt, user, schema):
    """One structured-output call. Returns (answer dict | None, usage, request, raw, retry_wait_s)."""
    if llm == "claude":
        # isolated: empty temp dir, our system prompt replaces Claude Code's, no tools/CLAUDE.md/memory/MCP
        argv = ["claude", "-p", "--model", model, "--effort", EFFORT, "--system-prompt", system_prompt,
                "--json-schema", json.dumps(schema), "--output-format", "json",
                "--tools", "", "--safe-mode", "--strict-mcp-config", "--no-session-persistence"]
        with tempfile.TemporaryDirectory(prefix="llm-search-") as sandbox:
            proc = subprocess.run(argv, input=user, capture_output=True, text=True, cwd=sandbox, timeout=600)
        resp = json.loads(proc.stdout) if proc.returncode == 0 else {}
        answer = None if resp.get("is_error", True) else resp.get("structured_output")
        u = resp.get("usage", {})
        usage = {"model": ", ".join(resp.get("modelUsage", {})),
                 "input_tokens": u.get("input_tokens", 0) + u.get("cache_read_input_tokens", 0)
                 + u.get("cache_creation_input_tokens", 0),
                 "output_tokens": u.get("output_tokens"), "cost_usd": resp.get("total_cost_usd")}
        return answer, usage, {"argv": argv, "stdin": user}, proc.stdout + proc.stderr, 0.0
    from google import genai
    from google.genai import errors, types
    key = os.environ.get("GEMINI_API_KEY") or (Path.home() / ".config/gemini/api_key").read_text().strip()
    config = {"system_instruction": system_prompt, "response_mime_type": "application/json",
              "response_json_schema": schema}
    client = genai.Client(api_key=key, http_options=types.HttpOptions(timeout=180_000))
    wait = 0.0
    for attempt in range(1, 11):                    # 503 / 429 / timeouts: retry, waiting not counted
        t = time.monotonic()
        try:
            resp = client.models.generate_content(model=model, contents=user,
                                                  config=types.GenerateContentConfig(**config))
            break
        except Exception as e:
            # daily free-tier quota (20 requests/day/model): retrying cannot help and costs requests
            if attempt == 10 or (isinstance(e, errors.ClientError) and (e.code != 429 or "PerDay" in str(e))):
                return None, {}, {"model": model, "config": config, "contents": user}, repr(e), wait
            print(f"[llm-search] gemini {getattr(e, 'code', type(e).__name__)}, retry {attempt}/9 in 120 s", flush=True)
            time.sleep(120)
            wait += time.monotonic() - t
    um = resp.usage_metadata
    usage = {"model": resp.model_version, "input_tokens": um.prompt_token_count,
             "output_tokens": (um.candidates_token_count or 0) + (um.thoughts_token_count or 0), "cost_usd": 0.0}
    answer = json.loads(resp.text) if resp.text else None
    return answer, usage, {"model": model, "config": config, "contents": user}, resp.model_dump_json(indent=1), wait


class LLMSearch(SearchTechnique):
    """One LLM call per turn -> one configuration."""

    def __init__(self, *pargs, **kwargs):
        super().__init__(*pargs, **kwargs)
        self.context = None                         # workload/system/space part of the prompt, built once
        self.calls = 0
        self.pending = False                        # our last config is not measured yet

    def handle_requested_result(self, result):
        self.pending = False

    def desired_configuration(self):
        t = TUNER
        a = t.args
        # nothing measured yet, or our last config not measured yet: "waiting for results" (OpenTuner asks
        # --parallelism configs per round before measuring; without this the LLM would see the same history
        # and propose the same config several times)
        if t.out is None or not t.records or self.pending:
            return False
        space = t.space
        if self.context is None:
            ctx = build_context(SimpleNamespace(objective=a.objective, weight=a.weight, history=[], profile=None),
                                t.wl, t.reg, space)
            del ctx["previous_runs"]
            self.context = ctx
        best = self.driver.best_result
        best_cfg = {n: v for n, v in best.configuration.data.items() if n in space} if best else {}
        history = [{"eval": a.eval_offset + i + 1, "changed_vs_default": R.config_diff(cfg, t.reg),
                    "score": round(score, 4), **({"failed": err[:120]} if err else {})}
                   for i, (cfg, m, score, err) in enumerate(t.records)]
        user = json.dumps({**self.context,
                           "best_so_far": {"score": round(best.accuracy, 4) if best else None,
                                           "changed_vs_default": R.config_diff(best_cfg, t.reg)},
                           "tried_so_far": history}, indent=1, default=str)
        props = {n: ({"type": "integer"} if k.type in ("int", "pow2") else
                     {"type": "boolean"} if k.type == "bool" else {"type": "string", "enum": list(k.values)})
                 for n, k in space.items()}
        schema = {"type": "object", "additionalProperties": False, "required": ["config", "reason"],
                  "properties": {"reason": {"type": "string"},
                                 "config": {"type": "object", "properties": props, "required": list(props),
                                            "additionalProperties": False}}}

        start = time.monotonic()
        answer, usage, request, raw, wait = llm_call(t.llm, t.llm_model, t.system_prompt, user, schema)
        t.t0 += wait                                # waiting on failed attempts is not tuning time
        self.calls += 1
        calls_dir = t.out / "llm_calls"
        calls_dir.mkdir(exist_ok=True)
        B.dump(calls_dir / f"{self.calls:04d}_request.json", request)
        (calls_dir / f"{self.calls:04d}_response.txt").write_text(raw)

        cfg, fixed_up = {}, []
        proposed = (answer or {}).get("config", {})
        for n, k in space.items():
            v = proposed.get(n)
            ok = (isinstance(v, bool) if k.type == "bool" else
                  v in k.values if k.type == "enum" else
                  isinstance(v, int) and k.min <= v <= k.max and (k.type == "int" or v & (v - 1) == 0))
            if not ok:
                fixed_up.append(n)
                v = best_cfg.get(n, k.default if k.default is not None else k.min)
            cfg[n] = v
        rec = {"call": self.calls, "for_eval": a.eval_offset + len(t.records) + 1,
               "wall_s": round(time.monotonic() - start - wait, 1), "retry_wait_s": round(wait, 1), **usage,
               "answered": answer is not None, "proposed_changes": R.config_diff(cfg, t.reg),
               "reason": (answer or {}).get("reason"), "out_of_domain_replaced": fixed_up}
        with open(t.out / "llm_calls.jsonl", "a") as f:
            f.write(json.dumps(rec, default=str) + "\n")
        print(f"[llm-search] call {self.calls}: {rec['wall_s']} s, changes {rec['proposed_changes']}", flush=True)
        self.pending = True
        if answer is None:                          # the LLM never answered: a random config, logged as such
            return self.manipulator.random()
        return cfg


# OpenTuner deep-copies the technique tree, so the technique finds the tuner here instead of holding it
TUNER = None
register(AUCBanditMetaTechnique([
    differentialevolution.DifferentialEvolutionAlt(),
    evolutionarytechniques.UniformGreedyMutation(),
    evolutionarytechniques.NormalGreedyMutation(mutation_rate=0.3),
    simplextechniques.RandomNelderMead(),
    LLMSearch(),
], name="AUCBanditMetaTechniqueLLM"))


class LLMSearchTuner(B.LlamaBenchTuner):
    def __init__(self, args):
        super().__init__(args)
        self.llm, self.llm_model = LLM_ARGS.llm, LLM_ARGS.llm_model or MODELS[LLM_ARGS.llm]
        self.system_prompt = Path(LLM_ARGS.prompt).read_text().strip()
        self.kind = f"llm-search-{self.llm}"
        self.desc = (f"LLM SEARCH: OpenTuner's default bandit ensemble plus an LLM technique ({self.llm}, "
                     f"{self.llm_model}) that proposes one configuration per turn. Prompt: {LLM_ARGS.prompt}")
        global TUNER
        TUNER = self


if __name__ == "__main__":
    p = argparse.ArgumentParser(add_help=False)
    p.add_argument("--llm", choices=MODELS, default="claude")
    p.add_argument("--llm-model")
    p.add_argument("--prompt", default=str(PROMPT))
    LLM_ARGS, rest = p.parse_known_args()
    sys.argv = [sys.argv[0], *rest, "--technique", "AUCBanditMetaTechniqueLLM"]
    B.LlamaBenchTuner = LLMSearchTuner              # run_opentune_base.main() builds this class
    B.main()
