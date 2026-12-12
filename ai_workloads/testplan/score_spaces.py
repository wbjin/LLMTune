"""Score LLM restrict answers (space.json) against this system's measured data.
  bad settings = (knob, value) pairs of enum/bool knobs that scored below 0.5x baseline in >= 90% of at least 10
                 evaluations, over all plain OpenTuner runs of this model and platform
  best configs = best_config.json of every finished run of this model and platform (all methods)
For every run folder listed in an index file: share of bad settings removed, share of best configs still reachable.
    python3 testplan/score_spaces.py <platform> <model stem> <index file listing the run commands>"""
import collections, json, re, sys
from pathlib import Path
platform, model, index = sys.argv[1:4]
runs = Path("runs")
mine = [d for d in runs.glob(f"*_llama-{model}_{platform}_*") if (d / "trials.jsonl").exists()]
count, low = collections.Counter(), collections.Counter()
for d in mine:
    if "opentune-base" not in d.name: continue
    for l in (d / "trials.jsonl").read_text().splitlines():
        if not l.strip(): continue
        r = json.loads(l)
        for k, v in r["config"].items():
            if isinstance(v, (bool, str)):
                count[(k, v)] += 1; low[(k, v)] += r["score"] < 0.5
bad = sorted(kv for kv in count if count[kv] >= 10 and low[kv] / count[kv] >= 0.9)
best = [json.loads((d / "best_config.json").read_text()) for d in mine if (d / "best_config.json").exists()]
allowed = lambda sp, k, v: sp["fixed"][k] == v if k in sp["fixed"] else (
    True if k not in sp["ranges"] else (sp["ranges"][k]["min"] <= v <= sp["ranges"][k]["max"] if "min" in sp["ranges"][k] else v in sp["ranges"][k]["values"]))
print(f"bad settings ({len(bad)}): {', '.join(f'{k}={v}' for k, v in bad)}")
print(f"best configs: {len(best)} runs\n")
print("| restrict at | LLM | bad removed | best configs kept | folder |\n|---|---|---|---|---|")
folders = sorted(runs.glob(f"*_llama-{model}_{platform}_llm-restrict-*"), key=lambda p: p.name)
started = [l for l in Path(index).read_text().splitlines() if " start: " in l]
for d in (folders[-len(started):] if started else []):
    sp = json.loads((d / "space.json").read_text())
    removed = sum(not allowed(sp, k, v) for k, v in bad)
    kept = sum(all(k not in sp["fixed"] and k not in sp["ranges"] or allowed(sp, k, v) for k, v in c.items()) for c in best)
    m = re.search(r"llm-restrict-(\d+)pct-(\w+)_", d.name)
    print(f"| {m.group(1)}% | {m.group(2)} | {removed}/{len(bad)} | {kept}/{len(best)} | {d.name[:15]} |")
