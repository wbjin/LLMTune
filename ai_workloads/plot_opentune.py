"""Plot an OpenTuner run's trials.jsonl per iteration (one evaluated config): score of each
iteration, best so far, and failed / timed-out / constraint-rejected iterations (drawn at
score 0). A green dashed line marks the best iteration, with the minutes of tuning it took to reach
it under the x axis; a gray one ("~best") marks the earliest iteration within run-to-run noise of the
best (2*sqrt(2)*sigma, sigma from baseline.json and the best's repetitions), if clearly earlier. Right axis: the score in raw units (generation tok/s or TTFT ms), from the baseline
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

meta = src.with_name("meta.json")
meta = json.loads(meta.read_text()) if meta.exists() else {}
timeout = (meta.get("args") or {}).get("timeout")

fig, ax = plt.subplots(figsize=(11, 4.8))
ax.axhline(1.0, color="gray", linestyle="--", linewidth=1, label="baseline (1.0)")
by_llm = lambda r: r.get("requestor") == "LLMSearch"          # configs proposed by the LLM search technique
ax.plot([r["eval"] for r in ok if not by_llm(r)], [r["score"] for r in ok if not by_llm(r)], ".", label="iteration")
ax.plot([r["eval"] for r in bad], [0] * len(bad), "x", color="tab:red", label="failed / skipped" + (f"\n(timeout: {timeout} s)" if timeout else ""))
if any(map(by_llm, recs)):
    new_best, prev = 0, 0.0                                     # LLM proposals that raised the best so far
    for r in recs:
        new_best += by_llm(r) and r["score"] > prev
        prev = max(prev, r["score"])
    llm_ok = [r for r in ok if by_llm(r)]
    ax.plot([r["eval"] for r in llm_ok], [r["score"] for r in llm_ok], "D", ms=7, color="magenta", mec="black",
            mew=0.6, label=f"LLM search proposal\n({sum(map(by_llm, recs))}, {new_best} new best)")
    if llm_bad := [r for r in bad if by_llm(r)]:
        ax.plot([r["eval"] for r in llm_bad], [0] * len(llm_bad), "D", ms=7, mfc="none", mec="magenta", mew=1.2,
                label="LLM search, failed")
ax.step([r["eval"] for r in recs], line, where="post", color="tab:orange", label="best so far")
ax.set_xlabel(f"iteration  (run: {recs[-1]['elapsed_s'] / 60:.1f} min of tuning)", labelpad=24)
ax.set_ylabel("score")
ax.set_ylim(top=max(line) * 1.15)                   # headroom for the peak label

# Right axis: the same score in raw units, from the baseline in meta.json.
# throughput: tg = score * tg0.  latency: ttft = ttft0 / score (so it runs non-linearly, top = fastest).
base = meta.get("baseline") or {}
in_raw = lambda s: ""                                 # score -> " (<raw value>)" for the peak label
if meta.get("objective") == "throughput" and base.get("tg_tps"):
    raw = ax.secondary_yaxis("right", functions=(lambda s: s * base["tg_tps"], lambda v: v / base["tg_tps"]))
    unit = "images/s" if "_onnx-" in str(src) else "tok/s"          # ONNX workload: images/s in the tg_tps field
    raw.set_ylabel("generation (tok/s)" if unit == "tok/s" else "throughput (images/s)")
    in_raw = lambda s: f" ({s * base['tg_tps']:.1f} {unit})"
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
    best_box = ax.annotate(f"Best: {peak['score']:.3f}x{in_raw(peak['score'])}", (peak["eval"], peak["score"]),
                xytext=(-40 if right_half else 40, 18), textcoords="offset points",
                ha="right" if right_half else "left", va="center", fontsize=12,
                bbox=dict(boxstyle="round", fc="white", ec="black", alpha=0.9),
                arrowprops=dict(arrowstyle="-|>", color="black", lw=1.3, mutation_scale=14))
    # "~best": earliest iteration within run-to-run noise of the best. sigma = the larger of the in-run
    # baseline's CV and the best config's own repetition CV; two independent measurements differ by
    # sigma*sqrt(2), so 2*sqrt(2)*sigma is a ~95% band. Shown only if it comes >10% of the run earlier.
    metric, rep = {"throughput": ("tg_tps", "tg_tps"), "latency": ("ttft_s", "pp_tps")}.get(meta.get("objective"), (None, None))
    bfile = next((f for f in (src.with_name("baseline.json"), src.with_name("warmup") / "baseline.json",
                              Path(__file__).parent / str((meta.get("args") or {}).get("baseline")))
                  if f.is_file()), None)
    bstat = json.loads(bfile.read_text()).get(metric) if bfile and metric else None
    markers, place_near = [(peak, "tab:green", "", None)], None
    if bstat and bstat["mean"]:
        pm = peak["measurement"]
        sigma = max(bstat["sd"] / bstat["mean"], pm.get(f"{rep}_sd", 0) / pm[rep] if pm.get(rep) else 0)
        band = 2 * 2 ** 0.5 * sigma
        near = next(r for r in ok if r["score"] >= peak["score"] * (1 - band))
        if peak["elapsed_s"] - near["elapsed_s"] > 0.1 * recs[-1]["elapsed_s"]:
            markers.append((near, "dimgray", "~best ", f"~best (within {band * 100:.1f}%)"))
            place_near = near                       # its score label is placed after the final layout
    # dashed line at the iteration, minutes since tuning start under the x axis; if a tick label sits
    # right above it, the box goes lower and the arrow ends below the label
    lo, hi = ax.get_xlim()
    ticks = [t for t in ax.get_xticks() if lo <= t <= hi]
    if len(markers) > 1:
        ax.xaxis.labelpad = 30
    for r, color, text, label in markers:
        ax.axvline(r["eval"], color=color, linestyle="--", linewidth=1.2, label=label)
        on_tick = any(abs(t - r["eval"]) < 0.05 * (hi - lo) for t in ticks)
        if on_tick:
            ax.xaxis.labelpad = 36
        ax.annotate(f"{text}{r['elapsed_s'] / 60:.1f} min", (r["eval"], 0), xycoords=("data", "axes fraction"),
                    xytext=(0, -42 if on_tick else -30), textcoords="offset points", ha="center", va="center",
                    fontsize=11, color=color, bbox=dict(boxstyle="round", fc="white", ec=color),
                    arrowprops=dict(arrowstyle="-|>", color=color, lw=1.2, mutation_scale=12,
                                    shrinkB=22 if on_tick else 2))
if (src_llm := meta.get("llm_source") or {}).get("warmup_evals"):   # mid-run LLM restrict (one line per call)
    for i, at in enumerate(src_llm.get("restrict_at_evals") or [src_llm["warmup_evals"]]):
        ax.axvline(at + 0.5, color="tab:purple", linestyle=":", linewidth=1.5,
                   label="LLM restrict" if i == 0 else None)
ax.grid(alpha=0.3)
ax.legend(loc="center left", bbox_to_anchor=(1.12, 0.5), fontsize=12)          # right of the right axis
ax.set_title(src.parent.name, fontsize=11)
fig.tight_layout()
if ok and place_near:
    near = place_near
    # score label centred on the gray ~best line, at the same height as the Best box: the full label if it
    # does not touch the Best box, else only the raw value; if neither fits, the raw value below the point.
    fig.canvas.draw()
    best_bb = best_box.get_bbox_patch().get_window_extent()
    best_y = ax.transData.inverted().transform((0, (best_bb.y0 + best_bb.y1) / 2))[1]
    short = in_raw(near["score"]).strip() or f"{near['score']:.3f}x"
    frame = ax.get_window_extent()
    for text, y in ((f"~best: {near['score']:.3f}x{in_raw(near['score'])}", best_y), (short, best_y),
                    (short, None)):
        box = ax.annotate(text, (near["eval"], near["score"]), ha="center", va="center", fontsize=11,
                          color="dimgray", bbox=dict(boxstyle="round", fc="white", ec="dimgray", alpha=0.9),
                          **({"xytext": (near["eval"], y), "textcoords": "data"} if y is not None else
                             {"xytext": (0, -26), "textcoords": "offset points"}))
        fig.canvas.draw()
        bb = box.get_bbox_patch().get_window_extent()
        if y is None or (not bb.expanded(1.05, 1.1).overlaps(best_bb)
                         and frame.x0 <= bb.x0 and bb.x1 <= frame.x1):
            break
        box.remove()
fig.savefig(out, dpi=120)
print(out)
