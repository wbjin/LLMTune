"""Standalone LLM agent (method 1): an LLM agent tunes llama bench on its own, without OpenTuner and without
prepared history. It gets the software, a run script and the objective, and changes configs and reruns until the
budget is used.

    python run_llm_oneshot.py --platform linux-desktop --model ~/models/Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf \
        --budget-s 1800 --timeout 300
    python run_llm_oneshot.py --platform windows --model /mnt/c/Users/<you>/llama-b11429-win-vulkan/<model>.gguf ...
        (Windows llama.exe via WSL interop: model path and GGML_* vars are translated; /mnt/r is hidden too)

1. in-run baseline: 1 discarded warm-up + 5 default-config runs (same as run_opentune_base.py), baseline.json
2. sandbox ~/llmtune-agent/<run name>/ (outside the project folder) with TASK.md and `bench`: runs `llama bench`
   with the fixed workload (model, -p, -n, -r) plus the agent's options / GGML_* env vars, prints the result
   and logs every call to trials.jsonl (score = generation tok/s / baseline, elapsed_s since the agent started)
3. the agent: `claude -p` (Opus, effort high, tools Bash/Read/Write/Edit, no web, no CLAUDE.md / memory /
   skills / MCP) inside bubblewrap: the project folder, ~/.claude/projects, ~/.cache/llmtune, ~/.venvs,
   ~/.config/gemini, /tmp and ~/.bash_history are hidden (empty), so it sees only its sandbox, llama.cpp and the model.
   It is stopped when --budget-s is used up; its thinking time counts.
4. the sandbox files (trials.jsonl, TASK.md, its notes, agent_transcript.jsonl) are copied into the run folder.

ONNX workload (--platform windows-onnx, ResNet-50): `bench` runs ort_bench.py (a read-only copy in the sandbox) with
the fixed workload of params/windows-onnx.toml plus the agent's ort_bench.py options; score = images/s / baseline.
The downloads folder (Windows Python, model) stays visible in the sandbox; the rest of /mnt/r is hidden.

Output: runs/<timestamp>_<llama|onnx>-<model>_<platform>_llm-oneshot-claude_throughput/
    baseline.json, meta.json, trials.jsonl (requestor "LLMAgent"; config = {"args": [...], "env": {...}}),
    best_config.json, progress.png, agent_transcript.jsonl (every message and tool call), sandbox/ (its files)
"""
import argparse
import json
import os
import shutil
import signal
import subprocess
import sys
import time
from dataclasses import asdict, replace
from pathlib import Path

from run_baseline import summarize
from test_helper_functions import knobs as K
from test_helper_functions import platforms as P
from test_helper_functions import report as R
from test_helper_functions import system
from test_helper_functions import workload as W
from test_helper_functions.cli import dump, workload_args, workload_from

MODEL = "claude-opus-5-5"
EFFORT = "high"
SANDBOXES = Path.home() / "llmtune-agent"
HIDDEN = [Path.home() / "Nextcloud", Path("/mnt/r"), Path.home() / ".claude/projects", Path.home() / ".cache/llmtune",
          Path.home() / ".venvs", Path.home() / ".config/gemini", Path("/tmp")]

# The agent's run script. Placeholders are filled in by main(). Standalone: no project imports.
BENCH = r'''#!/usr/bin/env python3
"""bench [llama bench options] : one benchmark of the fixed workload with your options. Set GGML_* environment
variables in front of it (GGML_VK_DISABLE_F16=1 ./bench -t 8). Prints the result; every call is logged."""
import json, os, statistics, subprocess, sys, time
from datetime import datetime
LLAMA, MODEL, N_PROMPT, N_GEN, REPS, TIMEOUT = __LLAMA__, __MODEL__, __N_PROMPT__, __N_GEN__, __REPS__, __TIMEOUT__
BASE_TG, T0_FILE, LOG, BUDGET_S = __BASE_TG__, __T0_FILE__, __LOG__, __BUDGET_S__
FIXED = {"-m", "--model", "-p", "--n-prompt", "-n", "--n-gen", "-r", "--repetitions", "-d", "--n-depth",
         "-o", "--output", "-oe", "--output-err", "-pg", "--delay", "-gp"}
args = sys.argv[1:]
if bad := [a for a in args if a.split("=")[0] in FIXED]:
    sys.exit(f"bench: {bad} are part of the fixed workload and cannot be changed")
if any(a in ("-h", "--help") for a in args):
    os.execv(LLAMA, [LLAMA, "bench", "--help"])
if os.environ.get("GGML_VK_PREFER_HOST_MEMORY"):
    sys.exit("bench: GGML_VK_PREFER_HOST_MEMORY is disabled on this machine")
env = {k: v for k, v in os.environ.items() if k.startswith("GGML_")}
if LLAMA.lower().endswith(".exe"):       # Windows llama.exe via WSL interop: only vars listed in WSLENV reach it
    os.environ["WSLENV"] = ":".join(filter(None, [os.environ.get("WSLENV", "")] + list(env)))
argv = [LLAMA, "bench", "-m", MODEL, "-p", str(N_PROMPT), "-n", str(N_GEN), "-r", str(REPS), "-o", "json", *args]
t = time.monotonic()
m, err = {"ok": False}, None
try:
    p = subprocess.Popen(argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    try:
        p.stdout, p.stderr = p.communicate(timeout=TIMEOUT)
    except subprocess.TimeoutExpired:
        p.terminate()                     # SIGTERM first, SIGKILL only after 10 s
        try:
            p.communicate(timeout=10)
        except subprocess.TimeoutExpired:
            p.kill()
            p.communicate()
        raise
    tests = json.loads(p.stdout) if p.returncode == 0 else None
    if tests is None:
        err = (p.stderr.strip().splitlines() or ["failed"])[-1]
    elif len(tests) != 2:
        err = f"{len(tests)} tests: give one value per option (one configuration per call)"
    else:
        pp = next(x for x in tests if x["n_gen"] == 0)
        tg = next(x for x in tests if x["n_prompt"] == 0)
        m = {"ok": True, "pp_tps": pp["avg_ts"], "pp_tps_sd": pp["stddev_ts"], "tg_tps": tg["avg_ts"],
             "tg_tps_sd": tg["stddev_ts"], "ttft_s": N_PROMPT / pp["avg_ts"], "tpot_ms": 1000 / tg["avg_ts"]}
except subprocess.TimeoutExpired:
    err = f"timeout ({TIMEOUT} s)"
except (json.JSONDecodeError, StopIteration, KeyError) as e:
    err = f"could not parse llama bench output: {e}"
m["wall_s"] = round(time.monotonic() - t, 1)
score = m["tg_tps"] / BASE_TG if m["ok"] else 0.0
n = sum(1 for _ in open(LOG)) if os.path.exists(LOG) else 0
elapsed = time.time() - float(open(T0_FILE).read())
rec = {"eval": n + 1, "requestor": "LLMAgent", "config": {"args": args, "env": env}, "changed_vs_default":
       {**{k: v for k, v in env.items()}, **({"args": " ".join(args)} if args else {})}, "measurement": m,
       "score": score, "error": err, "elapsed_s": round(elapsed, 2),
       "finished_at": datetime.now().isoformat(timespec="seconds")}
with open(LOG, "a") as f:
    f.write(json.dumps(rec) + "\n")
if m["ok"]:
    print(f"generation {m['tg_tps']:.2f} tok/s (sd {m['tg_tps_sd']:.2f}), score {score:.3f} x baseline; "
          f"prompt processing {m['pp_tps']:.1f} tok/s; {m['wall_s']} s")
else:
    print(f"FAILED: {err} ({m['wall_s']} s)")
print(f"time left: {max(0, BUDGET_S - elapsed) / 60:.1f} min")
'''

TASK = """# Task

Tune llama.cpp for the highest **token generation throughput** on this machine, by experiment.

- Workload (fixed): `llama bench` with model {model} ({size_gb:.1f} GB), a {n_prompt}-token prompt-processing test
  and a {n_gen}-token generation test, {reps} repetitions each.
- Score: generation speed (tok/s) / the default configuration's generation speed, {base_tg:.2f} tok/s (score 1.0).
- Machine: {cpu}, {ram_gb} GB RAM, GPU: {gpu}. OS: {os}. llama.cpp build b11429 at {llama}
  (Vulkan backend; `{llama} bench --help` lists every option).
- Run a benchmark: `./bench [llama bench options]`, with GGML_* environment variables in front if you want
  (e.g. `GGML_SOME_VAR=1 ./bench -t 8 -fa on`). One configuration per call (no comma lists). The model, -p, -n,
  -r, -d and -o are fixed. One call takes roughly {eval_s:.0f} s with the defaults. Every call is logged.
- Time: you have {budget_min:.0f} minutes in total, counted from now, including your own thinking time. Each ./bench
  call prints the time left. Use all of it: keep trying configurations until you are stopped (finishing early does
  not end the run sooner, it only leaves time unused). The best configuration measured by then counts.
- Do not change system settings (sysfs, power, CPU or GPU clock settings, sudo); only llama bench options and
  GGML_* environment variables. Work only in this folder.

Before the time is up, write your best configuration (the exact ./bench command) to best.txt.
"""

# The agent's run script for the ONNX workload (ort_bench.py). Same logging as BENCH; images/s in tg_tps.
BENCH_ONNX = r'''#!/usr/bin/env python3
"""bench [ort_bench.py options] : one benchmark of the fixed workload with your options. Prints the result; every
call is logged."""
import json, os, subprocess, sys, time
from datetime import datetime
PY, SCRIPT, MODEL, REPS, FIXED_ARGS, TIMEOUT = __PY__, __SCRIPT__, __MODEL__, __REPS__, __FIXED_ARGS__, __TIMEOUT__
BASE, T0_FILE, LOG, BUDGET_S = __BASE_TG__, __T0_FILE__, __LOG__, __BUDGET_S__
FIXED = {"--model", "--reps", "--rep-s", "--warmup-s", "--batch", "--info"}
args = sys.argv[1:]
if bad := [a for a in args if a.split("=")[0] in FIXED]:
    sys.exit(f"bench: {bad} are part of the fixed workload and cannot be changed")
if any(a in ("-h", "--help") for a in args):
    os.execv(PY, [PY, SCRIPT, "--help"])
argv = [PY, SCRIPT, "--model", MODEL, "--reps", str(REPS), *FIXED_ARGS, *args]
t = time.monotonic()
m, err = {"ok": False}, None
try:
    p = subprocess.Popen(argv, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    try:
        out, errout = p.communicate(timeout=TIMEOUT)
    except subprocess.TimeoutExpired:
        p.terminate()                     # SIGTERM first, SIGKILL only after 10 s
        try:
            p.communicate(timeout=10)
        except subprocess.TimeoutExpired:
            p.kill()
            p.communicate()
        raise
    if p.returncode != 0:
        err = (errout.strip().splitlines() or ["failed"])[-1]
    else:
        r = json.loads(out.strip().splitlines()[-1])
        m = {"ok": True, "tg_tps": r["ips_mean"], "tg_tps_sd": r["ips_sd"], "tpot_ms": r["latency_ms"],
             "ttft_s": r["latency_ms"] / 1000}
except subprocess.TimeoutExpired:
    err = f"timeout ({TIMEOUT} s)"
except (json.JSONDecodeError, KeyError, IndexError) as e:
    err = f"could not parse ort_bench.py output: {e}"
m["wall_s"] = round(time.monotonic() - t, 1)
score = m["tg_tps"] / BASE if m["ok"] else 0.0
n = sum(1 for _ in open(LOG)) if os.path.exists(LOG) else 0
elapsed = time.time() - float(open(T0_FILE).read())
rec = {"eval": n + 1, "requestor": "LLMAgent", "config": {"args": args, "env": {}},
       "changed_vs_default": {"args": " ".join(args)} if args else {}, "measurement": m,
       "score": score, "error": err, "elapsed_s": round(elapsed, 2),
       "finished_at": datetime.now().isoformat(timespec="seconds")}
with open(LOG, "a") as f:
    f.write(json.dumps(rec) + "\n")
if m["ok"]:
    print(f"throughput {m['tg_tps']:.1f} images/s (sd {m['tg_tps_sd']:.1f}), score {score:.3f} x baseline; "
          f"latency {m['tpot_ms']:.2f} ms per image; {m['wall_s']} s")
else:
    print(f"FAILED: {err} ({m['wall_s']} s)")
print(f"time left: {max(0, BUDGET_S - elapsed) / 60:.1f} min")
'''

TASK_ONNX = """# Task

Tune ONNX Runtime for the highest **inference throughput** (images/s) on this machine, by experiment.

- Workload (fixed): {model} (ResNet-50 image classification, {size_gb:.2f} GB) at batch size {batch}, run by
  ort_bench.py (in this folder, read-only): {warmup_s:.0f} s warm-up, then {reps} timed repetitions of {rep_s:.0f} s each,
  random input data.
- Score: throughput (images/s) / the default configuration's throughput, {base_tg:.1f} images/s (score 1.0).
- Machine: {cpu}, {ram_gb} GB RAM, GPU: {gpu}. OS: {os}. ONNX Runtime with the DirectML execution provider
  (onnxruntime-directml), in Windows Python.
- Run a benchmark: `./bench [ort_bench.py options]` (e.g. `./bench --graph-opt extended --io-binding 1`).
  `./bench --help` lists the options; ort_bench.py shows what each one does. One configuration per call.
  --model, --batch, --reps, --rep-s and --warmup-s are fixed. One call takes roughly {eval_s:.0f} s with the defaults.
  Every call is logged.
- Time: you have {budget_min:.0f} minutes in total, counted from now, including your own thinking time. Each ./bench
  call prints the time left. Use all of it: keep trying configurations until you are stopped (finishing early does
  not end the run sooner, it only leaves time unused). The best configuration measured by then counts.
- Do not change system settings (power, CPU or GPU clock settings, admin rights); only ort_bench.py options.
  Work only in this folder.

Before the time is up, write your best configuration (the exact ./bench command) to best.txt.
"""


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    workload_args(p)
    p.add_argument("--budget-s", type=float, required=True, help="agent time in s (from its start; baseline not included)")
    p.add_argument("--baseline-trials", type=int, default=5)
    p.add_argument("--llm-model", default=MODEL)
    a = p.parse_args()
    wl = workload_from(a)
    reg = K.load(a.platform)
    plat = P.get()
    out = R.run_dir(wl.model, a.platform, "llm-oneshot-claude", "throughput")
    R.tee_console(out / "console.log")
    snap = system.snapshot(reg)

    # 1. in-run baseline, as in run_opentune_base.py
    t = time.monotonic()
    warm = W.run({}, reg, replace(wl, reps=1))
    print(f"[llm-oneshot] warm-up (discarded): {R.fmt_measurement(warm)}", flush=True)
    ms = []
    for i in range(a.baseline_trials):
        ms.append(W.run({}, reg, wl))
        print(f"[llm-oneshot] baseline {i + 1}/{a.baseline_trials}: {R.fmt_measurement(ms[-1])}", flush=True)
    s = summarize(ms)
    if not s["ok"]:
        raise SystemExit(f"[llm-oneshot] every baseline trial failed")
    dump(out / "baseline.json", {"run_type": "in-run baseline", "wall_s": round(time.monotonic() - t, 1), **s,
                                 "warmup_discarded": {k: v for k, v in asdict(warm).items() if k != "raw"},
                                 "per_trial": [{k: v for k, v in asdict(m).items() if k != "raw"} for m in ms]})
    base_tg = s["tg_tps"]["mean"]

    # 2. sandbox
    box = SANDBOXES / out.name
    box.mkdir(parents=True)
    t0_file, log = box / ".t0", box / "trials.jsonl"
    onnx = plat.workload == "onnx"
    if onnx:                                              # ort_bench.py: read-only copy in the sandbox (bound read-only)
        shutil.copy(W.BENCH, box / "ort_bench.py")
        (box / "ort_bench.py").chmod(0o444)
        bench = BENCH_ONNX
        fixed = [x for k, v in plat.bench for x in (f"--{k.replace('_', '-')}", str(v))]
        subs = {"__PY__": plat.llama, "__SCRIPT__": plat.host_path(str(box / "ort_bench.py")),
                "__MODEL__": plat.host_path(wl.model), "__REPS__": wl.reps, "__FIXED_ARGS__": fixed}
    else:
        bench = BENCH
        subs = {"__LLAMA__": plat.llama, "__MODEL__": plat.host_path(wl.model), "__N_PROMPT__": wl.n_prompt,
                "__N_GEN__": wl.n_gen, "__REPS__": wl.reps}
    for k, v in {**subs, "__TIMEOUT__": wl.timeout, "__BASE_TG__": base_tg,
                 "__T0_FILE__": str(t0_file), "__LOG__": str(log), "__BUDGET_S__": a.budget_s}.items():
        bench = bench.replace(k, repr(v))
    (box / "bench").write_text(bench)
    (box / "bench").chmod(0o755)
    gpu = next((l.split(":", 1)[1].strip() for l in (snap["devices"] or "").splitlines() if "Vulkan0" in l), "?")
    if gpu == "?" and plat.windows_exe:                   # ONNX platform: no llama --list-devices; ask Windows
        q = subprocess.run(["powershell.exe", "-NoProfile", "-Command",
                            "(Get-CimInstance Win32_VideoController).Name"], capture_output=True, text=True)
        gpu = ", ".join(l.strip() for l in q.stdout.splitlines() if l.strip()) or "?"
    ram_gb = round(os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 2**30)
    os_name = f"Linux {snap['kernel']}"
    if plat.windows_exe:                                  # Windows llama.exe run from WSL: describe the Windows host
        ram = subprocess.run(["powershell.exe", "-NoProfile", "-Command",
                              "(Get-CimInstance Win32_ComputerSystem).TotalPhysicalMemory"], capture_output=True, text=True)
        ram_gb = round(int(ram.stdout.strip()) / 2**30) if ram.stdout.strip().isdigit() else ram_gb
        os_name = "Windows 11; llama.cpp is the Windows build (llama.exe), started from this Linux (WSL) shell"
    if onnx:
        bp = dict(plat.bench)
        os_name = "Windows 11; ort_bench.py runs in Windows Python (python.exe), started from this Linux (WSL) shell"
        task = TASK_ONNX.format(model=Path(wl.model).name, size_gb=Path(wl.model).stat().st_size / 1e9,
                                batch=bp["batch"], warmup_s=bp["warmup_s"], rep_s=bp["rep_s"], reps=wl.reps,
                                base_tg=base_tg, cpu=snap["cpu"], ram_gb=ram_gb, gpu=gpu, os=os_name,
                                eval_s=s["wall_s"]["mean"], budget_min=a.budget_s / 60)
    else:
        task = TASK.format(model=Path(wl.model).name, size_gb=Path(wl.model).stat().st_size / 1e9, n_prompt=wl.n_prompt,
                           n_gen=wl.n_gen, reps=wl.reps, base_tg=base_tg, cpu=snap["cpu"],
                           ram_gb=ram_gb, gpu=gpu, os=os_name, llama=plat.llama,
                           eval_s=s["wall_s"]["mean"], budget_min=a.budget_s / 60)
    (box / "TASK.md").write_text(task)

    # 3. the agent, in bubblewrap with the project hidden
    hide = [x for h in HIDDEN if h.exists() for x in ("--tmpfs", str(h))]
    hist = Path.home() / ".bash_history"                  # earlier commands name the project
    hide += ["--ro-bind", "/dev/null", str(hist)] if hist.exists() else []
    if onnx:                                              # Windows Python + model live in the downloads folder
        dl = Path(plat.llama).parents[1]
        hide += ["--ro-bind", str(dl), str(dl), "--ro-bind", str(box / "ort_bench.py"), str(box / "ort_bench.py")]
    argv = ["bwrap", "--dev-bind", "/", "/", *hide, "--chdir", str(box), "--die-with-parent", "--",
            "claude", "-p", "--model", a.llm_model, "--effort", EFFORT, "--safe-mode", "--strict-mcp-config",
            "--no-session-persistence", "--tools", "Bash,Read,Write,Edit", "--dangerously-skip-permissions",
            "--output-format", "stream-json", "--verbose"]
    prompt = f"Read TASK.md in the current folder and do the task. Your time started now ({a.budget_s / 60:.0f} min)."
    dump(out / "meta.json", {"run_type": "llm-oneshot", "description": "LLM ONE-SHOT: standalone LLM agent (method 1)",
                             "objective": "throughput", "args": {**vars(a), "budget_s": a.budget_s},
                             "llm": {"llm": "claude", "model": a.llm_model, "effort": EFFORT}, "agent_argv": argv,
                             "prompt": prompt, "sandbox": str(box), "hidden": [str(h) for h in HIDDEN],
                             "baseline": {f: s[f]["mean"] for f in R.METRICS if f in s}, "system_before": snap})
    print(f"[llm-oneshot] baseline {base_tg:.2f} tok/s; agent starts in {box} for {a.budget_s / 60:.0f} min", flush=True)
    t0_file.write_text(str(time.time()))
    with open(out / "agent_transcript.jsonl", "w") as tr:
        proc = subprocess.Popen(argv, cwd=box, stdin=subprocess.PIPE, stdout=tr, stderr=subprocess.STDOUT,
                                text=True, start_new_session=True)
        proc.stdin.write(prompt)
        proc.stdin.close()
        try:
            rc = proc.wait(timeout=a.budget_s)
            print(f"[llm-oneshot] agent finished by itself after {(time.time() - float(t0_file.read_text())) / 60:.1f} min (exit {rc})")
        except subprocess.TimeoutExpired:
            os.killpg(proc.pid, signal.SIGTERM)          # the agent and any llama bench it started
            try:
                proc.wait(timeout=30)
            except subprocess.TimeoutExpired:
                os.killpg(proc.pid, signal.SIGKILL)
            print(f"[llm-oneshot] budget {a.budget_s:.0f} s used up: agent stopped", flush=True)

    # 4. results
    shutil.copytree(box, out / "sandbox", ignore=shutil.ignore_patterns(".t0"))
    if log.exists():
        shutil.copy(log, out / "trials.jsonl")
        rows = [json.loads(l) for l in log.read_text().splitlines() if l.strip()]
        ok = [r for r in rows if r["score"]]
        if ok:
            best = max(ok, key=lambda r: r["score"])
            dump(out / "best_config.json", best["config"])
            print(f"[llm-oneshot] {len(rows)} benchmarks, best {best['measurement']['tg_tps']:.2f} tok/s "
                  f"(score {best['score']:.3f}) at {best['elapsed_s'] / 60:.1f} min: {best['config']}")
        subprocess.run([sys.executable, str(Path(__file__).with_name("plot_opentune.py")), str(out / "trials.jsonl")])
    else:
        print("[llm-oneshot] the agent ran no benchmark")


if __name__ == "__main__":
    main()
