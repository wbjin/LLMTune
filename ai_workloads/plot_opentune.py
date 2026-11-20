"""Plot an OpenTuner run's trials.jsonl per iteration (one evaluated config): score of each
iteration, best so far, and failed / timed-out / constraint-rejected iterations (drawn at
score 0). Right axis: the score in raw units (generation tok/s or TTFT ms), from the baseline
in meta.json next to it.

    python plot_opentune.py runs/<…_opentune-base_throughput>/trials.jsonl [out.png]   # default: progress.png next to it
"""
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

plt.rcParams["font.size"] = 14                     # readable when scaled down in a report

src = Path(sys.argv[1])
out = sys.argv[2] if len(sys.argv) > 2 else src.with_name("progress.png")
recs = [json.loads(l) for l in src.read_text().splitlines() if l.strip("\0 ")]

ok = [r for r in recs if (r.get("measurement") or {}).get("ok")]
bad = [r for r in recs if r not in ok]
best, line = 0.0, []
for r in recs:
    best = max(best, r["score"])
    line.append(best)

fig, ax = plt.subplots(figsize=(11, 4.8))
ax.axhline(1.0, color="gray", linestyle="--", linewidth=1, label="baseline (1.0)")
ax.plot([r["eval"] for r in ok], [r["score"] for r in ok], ".", label="iteration")
ax.plot([r["eval"] for r in bad], [0] * len(bad), "x", color="tab:red", label="failed / skipped")
ax.step([r["eval"] for r in recs], line, where="post", color="tab:orange", label="best so far")
ax.set_xlabel("iteration")
ax.set_ylabel("score")
ax.set_ylim(top=max(line) * 1.15)                   # headroom for the peak label

# Right axis: the same score in raw units, from the baseline in meta.json.
# throughput: tg = score * tg0.  latency: ttft = ttft0 / score (so it runs non-linearly, top = fastest).
meta = src.with_name("meta.json")
meta = json.loads(meta.read_text()) if meta.exists() else {}
base = meta.get("baseline") or {}
in_raw = lambda s: ""                                 # score -> " (<raw value>)" for the peak label
if meta.get("objective") == "throughput" and base.get("tg_tps"):
    raw = ax.secondary_yaxis("right", functions=(lambda s: s * base["tg_tps"], lambda v: v / base["tg_tps"]))
    raw.set_ylabel("generation (tok/s)")
    in_raw = lambda s: f" ({s * base['tg_tps']:.1f} tok/s)"
elif meta.get("objective") == "latency" and base.get("ttft_s"):
    ms = base["ttft_s"] * 1000
    in_raw = lambda s: f" (TTFT {ms / s:.0f} ms)"
    to_ms = lambda s: ms / np.maximum(s, 1e-9)        # score -> TTFT ms, and back (same formula)
    raw = ax.secondary_yaxis("right", functions=(to_ms, to_ms))
    raw.set_ylabel("TTFT (ms)")
    lo, hi = ax.get_ylim()
    scores = [s for s in ax.get_yticks() if s > 0 and lo <= s <= hi]   # TTFT ticks on the score grid lines
    raw.set_yticks([ms / s for s in scores], [f"{ms / s:.0f}" for s in scores])
if ok:
    peak = max(ok, key=lambda r: r["score"])
    right_half = peak["eval"] > recs[-1]["eval"] / 2
    ax.annotate(f"Best: {peak['score']:.3f}x{in_raw(peak['score'])}", (peak["eval"], peak["score"]),
                xytext=(-40 if right_half else 40, 18), textcoords="offset points",
                ha="right" if right_half else "left", va="center", fontsize=12,
                bbox=dict(boxstyle="round", fc="white", ec="black", alpha=0.9),
                arrowprops=dict(arrowstyle="-|>", color="black", lw=1.3, mutation_scale=14))
ax.grid(alpha=0.3)
ax.legend(loc="center left", bbox_to_anchor=(1.12, 0.5), fontsize=12)          # right of the right axis
ax.set_title(src.parent.name, fontsize=11)
fig.tight_layout()
fig.savefig(out, dpi=120)
print(out)
