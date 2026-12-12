"""Score the prompt-test spaces against measured data. Run from LLMTune/ai_workloads."""
import json
import math
from pathlib import Path

from test_helper_functions import knobs as K

reg = K.load("windows")
full = {n: k for n, k in reg.items() if k.enabled and k.layer not in K.SYSTEM_LAYERS}


def size(k, rng=None):
    if k.type in ("int", "pow2"):
        lo, hi = (rng["min"], rng["max"]) if rng else (k.min, k.max)
        return hi - lo + 1 if k.type == "int" else int(math.log2(hi)) - int(math.log2(lo)) + 1
    return len(rng["values"]) if rng else len(k.values) if k.type == "enum" else 2


def allowed(sp, n, v):
    if n in sp["fixed"]:
        return sp["fixed"][n] == v
    r = sp["ranges"].get(n)
    if not r:
        return True
    return r["min"] <= v <= r["max"] if "min" in r else v in r["values"]


# measured best configs: every GPU throughput run (plain or restricted) of each model
bests = {m: [(d.name[:15], json.loads((d / "best_config.json").read_text()))
             for d in sorted(Path("runs").glob(f"*{m}*windows*throughput*")) if (d / "best_config.json").exists()]
         for m in ("Llama", "Qwen")}
full_layers = {"Llama": 33, "Qwen": 25}          # n_gpu_layers at or above this = whole model on the GPU
log_full = sum(math.log10(size(k)) for k in full.values())

rows = [json.loads(l) for l in Path("runs/prompt-tests/index.jsonl").read_text().splitlines()]
print(f"{'prompt':14s} {'context':13s} {'llm':7s} {'-log10':>6s} {'disasters':>9s} {'winners':>8s}  blocked by")
for r in rows:
    f = Path(r["folder"] or "") / "space.json"
    if r["status"] != "ok" or not f.exists():
        print(f"{r['prompt']:14s} {r['context']:13s} {r['llm']:7s} FAILED {r['status'][:60]}")
        continue
    sp = json.loads(f.read_text())
    m = "Llama" if r["context"].startswith("llama") else "Qwen"
    log_sp = sum(0 if n in sp["fixed"] else math.log10(size(k, sp["ranges"].get(n))) for n, k in full.items())
    dis = [not allowed(sp, "no_kv_offload", True), not allowed(sp, "vk_prefer_host_memory", True),
           not any(allowed(sp, "n_gpu_layers", v) for v in range(0, full_layers[m]))]
    blocked, ok = {}, 0
    for name, cfg in bests[m]:
        bad = [n for n, v in cfg.items() if n in full and not allowed(sp, n, v)
               and not (n == "n_gpu_layers" and v >= full_layers[m]          # any full-offload value is equivalent
                        and any(allowed(sp, n, x) for x in range(full_layers[m], 100)))]
        ok += not bad
        for n in bad:
            blocked[n] = blocked.get(n, 0) + 1
    print(f"{r['prompt']:14s} {r['context']:13s} {r['llm']:7s} {log_full - log_sp:6.1f} {sum(dis):>6d}/3 "
          f"{ok:>4d}/{len(bests[m])}  {', '.join(f'{n}({c})' for n, c in sorted(blocked.items(), key=lambda x: -x[1]))}")
