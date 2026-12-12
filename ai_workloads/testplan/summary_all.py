"""All workloads side by side (Windows; 30-min runs, Llama: 1-hour runs): plain OpenTuner vs LLM restrict (every single restrict point) vs LLM search.

    python testplan/summary_all.py [--out runs/summary-all]

Writes summary_curves.png (one panel per workload: throughput of the best config so far, as a multiple of the workload's median
in-run baseline; thin = single runs, thick = median) and SUMMARY.md (per workload and method: n, final best,
~best time, evaluations, share of evaluations below 0.5x baseline). Runs are selected and flagged as in
analyze.py (exclude.txt, INVALID, INCOMPLETE are left out; BASELINE runs count).
"""
import argparse
import statistics as st
from pathlib import Path

import numpy as np

import analyze as A

WORKLOADS = [  # title, platform, model, --since, tuning budget (s) (per-eval timeout differs: shown in the table)
    ("Qwen3.5 0.8B (LLM)", "windows", "Qwen3.5-0.8B-Q8_0", "20261130-02", 1800),
    ("Qwen3.5 4B (LLM)", "windows", "Qwen3.5-4B-Q4_K_M", "", 1800),
    ("Llama 3.1 8B (LLM)", "windows", "Meta-Llama-3.1-8B-Instruct-Q4_K_M", "20261202-19", 3600),   # 1 h: no cutoff after a late call
    ("ResNet-50 (ONNX Runtime)", "windows-onnx", "resnet50-v1-12", "", 1800),
]
STYLE = {"plain": A.style_of("plain OpenTuner"), "search": A.style_of("LLM search (claude)"),
         **{p: A.style_of(f"restrict at {p} (claude)") for p in A.RESTRICT}}   # same colors as analyze.py


def methods_of(runs):
    """[(key, short label, style)]: plain, every single restrict point (Claude, default prompt), LLM search."""
    pcts = sorted({r["key"].split()[1] for r in runs if r["key"].startswith("restrict ") and r["key"].endswith(" claude")
                   and "+" not in r["key"] and r["key"].split()[1] in STYLE}, key=lambda p: float(p.rstrip("%")))
    return ([("plain", "plain", "plain")] + [(f"restrict {p} claude", f"restrict {p}", p) for p in pcts]
            + [("search claude", "LLM search", "search")])


def runs_of(platform, model, since, budget, prompts=("-", "search", "my-prompt")):
    exclude = [l.split(" ", 1)[0] for l in (A.HERE / "exclude.txt").read_text().splitlines()
               if l.strip() and not l.startswith("#")]
    folders = [d for d in sorted(A.RUNS.glob(f"*_*-{model}_{platform}_*"))
               if d.name >= since and (d / "trials.jsonl").exists() and (d / "meta.json").exists()]
    out = []
    for d in folders:
        r = A.load(d, budget, platform)
        if not r or r["budget"] != budget or any(d.name.startswith(p) for p in exclude):
            continue
        if r["llm_calls"] and r["llm_answered"] < 0.8 * r["llm_calls"]:          # INVALID
            continue
        done_early = (r["key"].startswith("oneshot") and (d / "console.log").exists()   # the agent stopped itself:
                      and "finished by itself" in (d / "console.log").read_text())     # its result is final
        if (r["last"] < 0.95 * budget / 60 and not done_early) or r["prompt"] not in prompts:   # INCOMPLETE / other prompt
            continue
        out.append(r)
    return out


def legend_table(ax, rows, where=(0.52, 0.03), w=0.46):
    """Compact legend as a ruled table in the axes corner: line sample, method, n, evals, waste.
    rows = [(label, color slot, n, evals per run, waste %)]."""
    rh = 0.052                                           # row height (axes fraction)
    t = ax.inset_axes([where[0], where[1], w, rh * (len(rows) + 1)])
    t.set_xlim(0, 1)
    t.set_ylim(len(rows) + 1, 0)
    t.axis("off")
    t.add_patch(A.plt.Rectangle((0, 0), 1, len(rows) + 1, facecolor="white", edgecolor="#b9b8b2", lw=0.8, alpha=0.95))
    cols = [(0.6, "n"), (0.79, "evals"), (0.98, "waste")]
    for x, h in cols:
        t.text(x, 0.55, h, ha="right", va="center", fontsize=8.5, color=A.INK)
    t.axhline(1, color="#b9b8b2", lw=0.8)
    for i, (label, slot, n, ev, waste) in enumerate(rows, start=1):
        y = i + 0.5
        sty = slot if isinstance(slot, tuple) else STYLE[slot]
        t.plot([0.03, 0.13], [y, y], color=sty[0], lw=2.2, ls=sty[1])
        t.text(0.16, y, label, va="center", fontsize=8, color=A.INK)
        for (x, _), v in zip(cols, (f"{n}", f"{ev:.0f}", f"{waste:.0f}%")):
            t.text(x, y, v, ha="right", va="center", fontsize=8.5, color=A.INK)
        if i < len(rows):
            t.axhline(i + 1, xmin=0.02, xmax=0.98, color="#e4e3de", lw=0.6)


def ylabel(platform):
    return f"best config so far: {'images/s' if platform.endswith('onnx') else 'generated tok/s'}\n(x default config)"


def best_so_far(r, grid, base):
    """Throughput of the run's best config so far (x workload baseline); before its first result = its own in-run baseline (the default
    config, measured before tuning starts), so medians over runs always include every run and never drop."""
    y = A.curve(r["rows"], grid) / base
    return np.where(np.isnan(y), r["base"] / base, y)


CRIT = ("near-best", "own best")
CRIT_DOC = {"near-best": "first time the run has 90% of the best gain any run found on the workload (across runs: did it get there at all, and when)",
            "own best": "first time the run is within its own measurement noise (2*sqrt(2)*sigma) of the best it found itself "
                        "(search efficiency only; what it achieved is the 'best' column)"}


def targets(runs, base):
    """Thresholds (x baseline) of both criteria for one workload / panel."""
    top = max(r["best"] for r in runs) / base
    return {"near-best": 1 + 0.9 * (top - 1)}


def t_crit(r, base, thr, budget, crit):
    """Minutes to the criterion: near-best (None = never within the budget) or the run's own best (always reached)."""
    return r["t_near"] if crit == "own best" else t_reach(r, base, thr[crit], budget)


def t_reach(r, base, thr, budget):
    """Minutes until the run's best so far reaches thr (x baseline); None = never within the budget."""
    grid = np.arange(0, budget / 60 + 0.01, 0.25)
    y = A.curve(r["rows"], grid) / base
    hit = np.nonzero(y >= thr)[0]
    return float(grid[hit[0]]) if len(hit) else None


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=__import__("argparse").RawDescriptionHelpFormatter)
    p.add_argument("--out", default=str(A.RUNS / "summary-all"))
    a = p.parse_args()
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    plt = A.plt
    plt.rcParams.update({"font.size": 12})
    fig, axes = plt.subplots(2, 2, figsize=(12, 8.2))
    lines = ["# All workloads: plain OpenTuner vs LLM restrict (each restrict point) vs LLM search (Windows; 30-min runs, Llama: 1-hour runs)", "",
             "Generated by `testplan/summary_all.py`. best = throughput (generation tok/s; ResNet: images/s) of the best config found in the run as a multiple of the workload's "
             "median in-run baseline; near-best = first time the run has 90% of the best gain any run found on that workload (never = not within the run's budget); own best = first time the run is within its own measurement noise of the best it found itself (search efficiency; what it achieved is the best column); below 0.5x = share "
             "of evaluations slower than half the baseline (wasted). Mean ± sd over n runs.", "",
             "| workload | method | n | best (x baseline) | near-best @ min | own best @ min | evaluations | below 0.5x | per-eval timeout (s) | budget (min) |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    fmt = lambda xs, d=2: (f"{st.mean(xs):.{d}f} ± {st.stdev(xs):.{d}f}" if len(xs) > 1 else f"{xs[0]:.{d}f}") if xs else "-"
    tfmt = lambda ts: fmt([t for t in ts if t is not None], 1) + (f" ({sum(t is None for t in ts)} never)" if None in ts else "")
    evals = {t: [] for t, *_ in WORKLOADS}
    for ax, (title, platform, model, since, budget) in zip(axes.flat, WORKLOADS):
        runs = runs_of(platform, model, since, budget)
        grid = np.arange(0, budget / 60 + 0.01, 0.25)
        base = st.median(r["base"] for r in runs) if runs else 1
        thr = targets(runs, base)
        for key, label, slot in methods_of(runs):
            g = [r for r in runs if r["key"] == key]
            if not g:
                continue
            ys = np.array([best_so_far(r, grid, base) for r in g])
            for y in ys:
                ax.plot(grid, y, color=STYLE[slot][0], lw=1, alpha=0.25)
            ax.plot(grid, np.nanmedian(ys, axis=0), color=STYLE[slot][0], lw=2.4, ls=STYLE[slot][1])
            evals[title].append((label, slot, st.mean(r["evals"] for r in g), st.mean(r["waste"] * r["evals"] for r in g), len(g)))
            tc = {c: [t_crit(r, base, thr, budget, c) for r in g] for c in CRIT}
            lines.append(f"| {title} | {label} | {len(g)} | {fmt([r['best'] / base for r in g])} | {tfmt(tc['near-best'])} "
                         f"| {tfmt(tc['own best'])} "
                         f"| {fmt([r['evals'] for r in g], 0)} | {fmt([100 * r['waste'] for r in g], 0)}% "
                         f"| {', '.join(sorted({str(r['timeout']) for r in g}))} | {budget // 60} |")
        ax.set_title(f"{title}, {budget // 60}-min runs\nbaseline {base:.0f} {'images/s' if platform.endswith('onnx') else 'tok/s'}",
                     fontsize=12, color=A.INK, loc="left")
        ax.set_xlim(0, budget / 60)
        ax.set_ylabel(ylabel(platform))
        ax.axhline(1, color=A.GRID, lw=1.2)
        ax.grid(color=A.GRID, lw=0.8)
        ax.set_axisbelow(True)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
        legend_table(ax, [(lab, slot, n, ev, 100 * w / ev if ev else 0) for lab, slot, ev, w, n in
                          [(e[0], e[1], e[2], e[3], e[4]) for e in evals[title]]])
    for ax in axes[1]:
        ax.set_xlabel("tuning time (minutes)\n(including LLM time)")
    fig.suptitle("Best configuration found so far: thick = median of runs, thin = single runs\nevals = evaluations (configs tested) per run (mean), waste = share slower than 0.5x baseline, failed or timed out", x=0.01, ha="left",
                 fontsize=13, color=A.INK)
    fig.tight_layout()
    fig.savefig(out / "summary_curves.png", dpi=130)
    lines += ["", "![best so far, all workloads](summary_curves.png)"]

    # evaluations per run: useful vs wasted (slower than half the baseline, failed or timed out)
    fig, axes = plt.subplots(2, 2, figsize=(12, 6.4))
    short = {"plain OpenTuner": "plain OpenTuner", "LLM restrict at 0%": "LLM restrict 0%", "LLM search": "LLM search"}
    for ax, (title, *_ ) in zip(axes.flat, WORKLOADS):
        rows = evals[title][::-1]
        for i, (label, slot, n, wasted, _) in enumerate(rows):
            ax.barh(i, n - wasted, color=STYLE[slot][0], height=0.6)
            ax.barh(i, wasted, left=n - wasted, color="#5f5e5a", height=0.6, edgecolor="white", linewidth=2)
            ax.text(n + 3, i, f"{n:.0f} ({wasted:.0f} wasted)", va="center", fontsize=9.5, color=A.INK)
        ax.set_yticks(range(len(rows)), [r[0] for r in rows], fontsize=10)
        ax.set_xlim(0, max([r[2] for r in rows] + [1]) * 1.55)
        ax.set_title(f"{title}, {dict((w[0], w[4]) for w in WORKLOADS)[title] // 60}-min runs", fontsize=12, color=A.INK, loc="left")
        ax.grid(axis="x", color=A.GRID, lw=0.8)
        ax.set_axisbelow(True)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    for ax in axes[1]:
        ax.set_xlabel("evaluations per run (mean)")
    import textwrap                                      # caption under the panels
    cap = textwrap.fill("Evaluations per run: colored = useful, gray = wasted (slower than 0.5x baseline, failed or "
                        "timed out)", int(fig.get_figwidth() * 9.5))
    fig.tight_layout(rect=(0, 0.035 * (cap.count("\n") + 1) + 0.01, 1, 1))
    fig.text(0.01, 0.01, cap, ha="left", va="bottom", fontsize=13, color=A.INK)
    fig.savefig(out / "evaluations.png", dpi=130)
    lines += ["", "![evaluations per run](evaluations.png)"]

    # when to restrict: evaluations the LLM saw before its (single) restrict call vs time to near-best / best
    lines += ["", "## When to restrict (single restrict call)", "",
              "evaluations seen = evaluations that ran without error/timeout before the LLM call (0 = before any tuning). "
              f"near-best = {CRIT_DOC['near-best']}; own best = {CRIT_DOC['own best']}; never = not within the run's budget.", "",
              "| workload | evaluations seen by the LLM | near-best @ min | own best @ min | best (x baseline) |", "|---|---|---|---|---|"]
    panels = []
    for title, platform, model, since, budget in WORKLOADS:
        runs = runs_of(platform, model, since, budget)
        if not runs:
            continue
        base = st.median(r["base"] for r in runs)
        thr = targets(runs, base)
        single = [r for r in runs if r["key"].startswith("restrict ") and r["key"].endswith(" claude") and "+" not in r["key"]]
        pts = [(r["calls_at"][0]["measured"] if r.get("calls_at") else 0, {c: t_crit(r, base, thr, budget, c) for c in CRIT},
                r["best"] / base, r["key"].split()[1]) for r in single]
        plain = {c: [t_crit(r, base, thr, budget, c) for r in runs if r["key"] == "plain"] for c in CRIT}
        if len({x for x, *_ in pts}) >= 2:          # a panel needs at least two different restrict points
            panels.append((title, pts, plain, budget))
        for x, t, b, _ in sorted(pts, key=lambda p: p[0]):
            lines.append(f"| {title} | {x} | " + " | ".join('never' if t[c] is None else f'{t[c]:.1f}' for c in CRIT) + f" | {b:.2f} |")
    fig, axes = plt.subplots(2, len(panels), figsize=(4.6 * len(panels), 8.6), squeeze=False)
    for row, crit in enumerate(CRIT):
        for ax, (title, pts, plain, budget) in zip(axes[row], panels):
            NEVER = budget / 60 * 1.15
            by_x, pct_at, got = {}, {}, {}
            for x, t, b, pct in pts:
                by_x.setdefault(x, []).append(NEVER if t[crit] is None else t[crit])
                pct_at.setdefault(x, pct)
                got.setdefault(x, []).append(b)
            xs = sorted(by_x)
            ys = [st.median(by_x[x]) for x in xs]            # median of the runs at the same point
            ax.plot(xs, ys, color="#3a3936", lw=1.6, zorder=2)  # neutral line; each point in its restrict-% color
            for x, y in zip(xs, ys):
                c = STYLE[pct_at[x]][0] if pct_at[x] in STYLE else "#2b2b29"
                if y >= NEVER:
                    ax.scatter([x], [y], s=80, marker="x", color=c, linewidth=2.6, zorder=4)
                else:
                    ax.scatter([x], [y], s=60, color=c, edgecolor="white", linewidth=1.5, zorder=4)
                if crit == "own best":                   # what the run reached (a fast own best can be a poor one)
                    ax.annotate(f"{st.median(got[x]):.2f}x", (x, y), xytext=(0, 7), textcoords="offset points",
                                ha="center", fontsize=8, color=A.INK)
            pm = [t if t is not None else NEVER for t in plain[crit]]
            if pm:
                ax.axhline(st.median(pm), color=STYLE["plain"][0], lw=1.8, ls="--")
                ax.text(0.99, st.median(pm), f"plain (n={len(pm)})", transform=ax.get_yaxis_transform(),
                        ha="right", va="bottom", fontsize=9, color=A.INK)
            ax.set_ylim(0, NEVER * 1.08)
            ticks = list(range(0, budget // 60 + 1, 10 if budget <= 1800 else 20))
            if crit == "near-best":
                ax.set_yticks(ticks + [NEVER], [str(t) for t in ticks] + ["never"])
            else:
                ax.set_yticks(ticks)
                ax.set_ylim(0, budget / 60 * 1.08)
            ax.set_xlim(-2, max(x for x, *_ in pts) * 1.15 + 2)
            ax.set_title(f"{title}, {budget // 60}-min runs", fontsize=12, color=A.INK, loc="left")
            if row == 1:
                ax.set_xlabel("evaluations before the LLM restrict call")
            ax.grid(color=A.GRID, lw=0.8)
            ax.set_axisbelow(True)
            for side in ("top", "right"):
                ax.spines[side].set_visible(False)
        axes[row][0].set_ylabel("time to near-best config (min)" if crit == "near-best" else "time to its own best (min)")
    shown = sorted({pct for _, pts, _, _ in panels for *_, pct in pts if pct in STYLE}, key=lambda p: float(p.rstrip("%")))
    h = [plt.Line2D([], [], marker="o", ls="", color=STYLE[p][0], markersize=7) for p in shown]
    h += [plt.Line2D([], [], color=STYLE["plain"][0], ls="--", lw=1.8),
          plt.Line2D([], [], marker="x", ls="", color="#3a3936", markersize=8, mew=2.2)]
    l = [f"restrict at {p}" for p in shown] + ["plain OpenTuner (median)", "x = not within the run's budget"]
    fig.legend(h, l, loc="lower center", ncol=len(l), fontsize=10, frameon=False)
    fig.suptitle("When to restrict: plain OpenTuner for N evaluations, then one LLM restrict call (lower = better)\n"
                 "top row: near-best = 90% of the best gain any run found (across runs); bottom row: time to the run's OWN best (within its noise; search efficiency), label = what it reached (x baseline)",
                 x=0.01, y=0.995, ha="left", fontsize=12.5, color=A.INK)
    fig.tight_layout(rect=(0, 0.05, 1, 0.95))
    fig.savefig(out / "restrict_timing.png", dpi=130)
    lines += ["", "![when to restrict](restrict_timing.png)"]
    time_to_best(out, lines)
    time_table(out, lines)
    for fname, title, panels in FIGS:
        compare(out, lines, fname, title, panels)
    single_runs(out, lines)
    (out / "SUMMARY.md").write_text("\n".join(lines) + "\n")
    print(out / "SUMMARY.md")


W, L8, Q08, Q4, RN = "windows", "Meta-Llama-3.1-8B-Instruct-Q4_K_M", "Qwen3.5-0.8B-Q8_0", "Qwen3.5-4B-Q4_K_M", "resnet50-v1-12"
CUR = ("-", "search", "my-prompt")                       # current prompt (as in the other figures)
ALLP = CUR + ("p0-current", "p2-disasters")
P0, P2, MY = ("#eb6834", "--"), ("#6250d6", ":"), ("#2a78d6", "-")       # prompts figure: color = prompt version
st_ = A.style_of
CL, GE, PL = "#d97757", "#4285f4", "#5f5e5a"           # llm_compare only: Claude orange, Gemini blue, plain gray
# Comparison figures. Panel = (title, platform, model, since, budget s, prompts allowed, [(key, prompt or None, label, style)]).
# A key matches r["key"] (+ " +system" for system-knob runs); prompt None = any allowed prompt.
FIGS = [
    ("llm_compare.png", "Claude (orange) vs Gemini (blue) as the LLM, plain = gray; solid = restrict 0%, dashed = 20%, dotted = LLM search", [
        ("Qwen3.5 0.8B, 3 prompt versions pooled", W, Q08, "20261130-02", 1800, ALLP, [
            ("plain", None, "plain", (PL, "-")),
            ("restrict 0% claude", None, "0% Claude", (CL, "-")), ("restrict 0% gemini", None, "0% Gemini", (GE, "-")),
            ("restrict 20% claude", None, "20% Claude", (CL, "--")), ("restrict 20% gemini", None, "20% Gemini", (GE, "--")),
            ("search claude", None, "search Claude", (CL, ":")), ("search gemini", None, "search Gemini", (GE, ":"))]),
        ("Llama 3.1 8B (Gemini 0% run failed: 503)", W, L8, "20261202-19", 1800, CUR, [
            ("plain", None, "plain", (PL, "-")),
            ("restrict 0% claude", None, "0% Claude", (CL, "-")),
            ("restrict 20% claude", None, "20% Claude", (CL, "--")), ("restrict 20% gemini", None, "20% Gemini", (GE, "--"))])]),
    ("prompts.png", "Prompt versions of the restrict call (Claude); color = prompt here: blue = current, orange = p0, violet = p2", [
        ("Qwen3.5 0.8B, restrict at 0%", W, Q08, "20261130-02", 1800, ALLP, [
            ("restrict 0% claude", "my-prompt", "current", MY), ("restrict 0% claude", "p0-current", "p0", P0),
            ("restrict 0% claude", "p2-disasters", "p2", P2)]),
        ("Qwen3.5 0.8B, restrict at 20%", W, Q08, "20261130-02", 1800, ALLP, [
            ("restrict 20% claude", "my-prompt", "current", MY), ("restrict 20% claude", "p0-current", "p0", P0),
            ("restrict 20% claude", "p2-disasters", "p2", P2)]),
        ("Llama 3.1 8B, restrict at 0%", W, L8, "20261202-19", 1800, ALLP, [
            ("restrict 0% claude", "my-prompt", "current", MY), ("restrict 0% claude", "p2-disasters", "p2", P2)])]),
    ("multi_restrict.png", "One restrict call vs two (restrict again later with more history)", [
        ("Qwen3.5 0.8B", W, Q08, "20261130-02", 1800, CUR, [
            ("plain", None, "plain", st_("plain OpenTuner"))]
         + [(f"restrict {p} claude", None, p, st_(f"restrict at {p} (claude)")) for p in ("0%", "10%", "20%", "10+20%", "20+30%")]),
        ("Llama 3.1 8B", W, L8, "20261202-19", 1800, CUR, [
            ("plain", None, "plain", st_("plain OpenTuner"))]
         + [(f"restrict {p} claude", None, p, st_(f"restrict at {p} (claude)")) for p in ("0%", "20%", "50%", "0+20%", "20+50%")])]),
    ("methods_all.png", "All three LLM methods vs plain OpenTuner (one-shot = standalone LLM agent, method 1)", [
        ("Llama 3.1 8B, Windows, 30 min", W, L8, "20261202-19", 1800, CUR, [
            ("plain", None, "plain", st_("plain OpenTuner")), ("restrict 0% claude", None, "restrict 0%", st_("restrict at 0% (claude)")),
            ("search claude", None, "LLM search", st_("LLM search (claude)")), ("oneshot claude", None, "one-shot", st_("LLM one-shot"))]),
        ("Llama 3.1 8B, Windows, 1 hour", W, L8, "20261202-19", 3600, CUR, [
            ("plain", None, "plain", st_("plain OpenTuner")), ("restrict 0% claude", None, "restrict 0%", st_("restrict at 0% (claude)")),
            ("restrict 10% claude", None, "restrict 10%", st_("restrict at 10% (claude)")),
            ("restrict 20% claude", None, "restrict 20%", st_("restrict at 20% (claude)")),
            ("restrict 35% claude", None, "restrict 35%", st_("restrict at 35% (claude)")),
            ("search claude", None, "LLM search", st_("LLM search (claude)")), ("oneshot claude", None, "one-shot", st_("LLM one-shot"))]),
        ("Llama 3.1 8B, native Linux, 30 min", "linux-desktop", L8, "20261202-04", 1800, CUR, [
            ("plain", None, "plain", st_("plain OpenTuner")), ("restrict 0% claude", None, "restrict 0%", st_("restrict at 0% (claude)")),
            ("restrict 20% claude", None, "restrict 20%", st_("restrict at 20% (claude)")),
            ("search claude", None, "LLM search", st_("LLM search (claude)")), ("oneshot claude", None, "one-shot", st_("LLM one-shot"))])]),
]

# Single-run comparisons (single_runs.png): panel title, workload index in WORKLOADS, [(method key, label, color, run prefix or None)].
# None = the representative run of that method (closest to the method's median best and median time to own best).
PAIRS = [
    ("Qwen3.5 0.8B: plain vs LLM restrict 0%", 0, [("plain", "plain", None, None), ("restrict 0% claude", "restrict 0%", None, None)]),
    ("Qwen3.5 4B: plain vs LLM restrict 0%", 1, [("plain", "plain", None, None), ("restrict 0% claude", "restrict 0%", None, None)]),
    ("Llama 3.1 8B (1 h): plain vs LLM restrict 0%", 2, [("plain", "plain", None, None), ("restrict 0% claude", "restrict 0%", None, None)]),
    ("ResNet-50: plain vs LLM restrict 0%", 3, [("plain", "plain", None, None), ("restrict 0% claude", "restrict 0%", None, None)]),
    ("Qwen3.5 0.8B: plain vs LLM search", 0, [("plain", "plain", None, None), ("search claude", "LLM search", None, None)]),
    ("Qwen3.5 0.8B: restrict that cut out the best configs", 0,
     [("plain", "plain", None, None), ("restrict 0% claude", "restrict 0%", None, None),
      ("restrict 10% claude", "restrict 10%\n(ubatch limited to >= 128)", None, "20261130-194243")]),
]


def compare(out, lines, fname, suptitle, panels):
    """One comparison figure (one panel per entry of panels) + a SUMMARY.md table."""
    plt = A.plt
    fig, axes = plt.subplots(1, len(panels), figsize=(max(5.4 * len(panels), 10), 4.9), squeeze=False)
    lines += ["", f"## {suptitle}", "", f"![{fname}]({fname})", "",
              "| panel | method | n | best (x baseline) | near-best @ min | own best @ min | evaluations | waste |", "|---|---|---|---|---|---|---|---|"]
    fmt = lambda xs, d=2: (f"{st.mean(xs):.{d}f} ± {st.stdev(xs):.{d}f}" if len(xs) > 1 else f"{xs[0]:.{d}f}") if xs else "-"
    for ax, (title, platform, model, since, budgets, prompts, entries) in zip(axes[0], panels):
        budgets = budgets if isinstance(budgets, tuple) else (budgets,)
        runs = {b: runs_of(platform, model, since, b, prompts) for b in budgets}
        pool = [r for rs in runs.values() for r in rs]
        if not pool:
            ax.set_visible(False)
            continue
        base = st.median(r["base"] for r in pool)
        thr = targets(pool, base)
        rows = []
        for key, prompt, label, style, *b in entries:
            budget = b[0] if b else budgets[0]
            g = [r for r in runs[budget] if r["key"] == key and (prompt is None or r["prompt"] == prompt)]
            if not g:
                continue
            grid = np.arange(0, budget / 60 + 0.01, 0.25)
            ys = np.array([best_so_far(r, grid, base) for r in g])
            for y in ys:
                ax.plot(grid, y, color=style[0], lw=1, alpha=0.2)
            ax.plot(grid, np.nanmedian(ys, axis=0), color=style[0], lw=2.4, ls=style[1])
            rows.append((label, style, len(g), st.mean(r["evals"] for r in g), 100 * st.mean(r["waste"] for r in g)))
            tc = [[t_crit(r, base, thr, budget, c) for r in g] for c in CRIT]
            tf = lambda ts: fmt([t for t in ts if t is not None], 1) + (f" ({sum(t is None for t in ts)} never)" if None in ts else "")
            lines.append(f"| {title} | {label} | {len(g)} | {fmt([r['best'] / base for r in g])} | {tf(tc[0])} | {tf(tc[1])} "
                         f"| {fmt([r['evals'] for r in g], 0)} | {fmt([100 * r['waste'] for r in g], 0)}% |")
        legend_table(ax, rows, where=(0.4, 0.03), w=0.58)
        ax.set_title(f"{title}\nbaseline {base:.0f} {'images/s' if platform.endswith('onnx') else 'tok/s'}",
                     fontsize=11.5, color=A.INK, loc="left")
        ax.set_xlim(0, max(budgets) / 60)
        ax.set_ylabel(ylabel(platform) if ax is axes[0][0] or platform != panels[0][1] else "")
        ax.set_xlabel("tuning time (minutes)\n(including LLM time)")
        ax.axhline(1, color=A.GRID, lw=1.2)
        ax.grid(color=A.GRID, lw=0.8)
        ax.set_axisbelow(True)
        for side in ("top", "right"):
            ax.spines[side].set_visible(False)
    fig.suptitle(suptitle + "\nthick = median of runs, thin = single runs; evals = per run (mean), waste = share slower than 0.5x baseline",
                 x=0.01, ha="left", fontsize=12.5, color=A.INK)
    fig.tight_layout()
    fig.savefig(out / fname, dpi=130)
    plt.close(fig)


def time_to_best(out, lines):
    """time_to_best.png: one column per workload (header above the pair), top = time to the run's own best,
    bottom = time to near-best. Same method rows in every panel (gap where a workload has no such run)."""
    plt = A.plt
    data = []
    for title, platform, model, since, budget in WORKLOADS:
        runs = runs_of(platform, model, since, budget)
        if runs:
            base = st.median(r["base"] for r in runs)
            data.append((title, budget, runs, base, targets(runs, base)))
    allm = {}
    for *_, runs, _, _ in [(d[0], d[1], d[2], d[3], d[4]) for d in data]:
        for key, label, slot in methods_of(runs):
            allm.setdefault(key, (label, slot))
    order = ["plain"] + sorted([k for k in allm if k.startswith("restrict ")], key=lambda k: float(k.split()[1].rstrip("%"))) \
        + [k for k in allm if k.startswith("search")]
    rows_y = {k: len(order) - 1 - i for i, k in enumerate(order)}           # plain on top
    fig, axes = plt.subplots(2, len(data), figsize=(4.6 * len(data), 8.8), squeeze=False)
    lines += ["", "## Time to each run's own best, and to the near-best config", "", "![time to best](time_to_best.png)", "",
              f"own best = {CRIT_DOC['own best']}; near-best = {CRIT_DOC['near-best']}. Dots = single runs, tick = median "
              "(median shown only if more than half the runs got there); right of each row: n and the median best reached.", ""]
    for row, crit in enumerate(("own best", "near-best")):
        for col, (ax, (title, budget, runs, base, thr)) in enumerate(zip(axes[row], data)):
            ticklabel = {k: allm[k][0] for k in order}           # rows without runs keep their (empty) place
            NEVER = budget / 60 * 1.27
            right = NEVER + budget / 60 * 0.05 if crit == "near-best" else budget / 60 * 1.03
            for key in order:
                g = [r for r in runs if r["key"] == key]
                if not g:
                    continue
                label, slot = allm[key]
                y = rows_y[key]
                ts = [t_crit(r, base, thr, budget, crit) for r in g]
                xs = [NEVER if t is None else t for t in ts]
                jitter = np.linspace(-0.13, 0.13, len(xs)) if len(xs) > 1 else [0]
                ax.scatter(xs, [y + j for j in jitter], s=34, color=STYLE[slot][0], edgecolor="white", linewidth=0.8, zorder=3)
                if sum(t is not None for t in ts) * 2 > len(ts):          # median defined only if more than half got there
                    med = st.median(xs)
                    ax.plot([med, med], [y - 0.3, y + 0.3], color=STYLE[slot][0], lw=3, zorder=4)
                    if key == "plain":
                        ax.axvline(med, color=STYLE["plain"][0], lw=1.2, ls="--", zorder=1)
                ticklabel[key] = f"{label} (n={len(g)})" + (f"\nreached {st.median(r['best'] / base for r in g):.2f}x"
                                                            if crit == "own best" else "")
            ticks = list(range(0, budget // 60 + 1, 10 if budget <= 1800 else 20))
            if crit == "near-best":
                ax.set_xticks(ticks + [NEVER], [str(t) for t in ticks] + ["never"])
                ax.axvspan(budget / 60 * 1.08, right, color="#f4f3ef", zorder=0)
                ax.set_title(f"near-best: {thr[crit]:.3f}x baseline", fontsize=10.5, color=A.INK, loc="left")
                ax.set_xlabel("tuning time (minutes)\n(including LLM time)")
            else:
                ax.set_xticks(ticks)
                ax.set_title("time to its own best", fontsize=10.5, color=A.INK, loc="left")
                ax.text(0.0, 1.16, f"{title.replace('ONNX Runtime', 'ONNX')}, {budget // 60}-min runs", transform=ax.transAxes,
                        fontsize=12.5, fontweight="bold", color=A.INK, ha="left")
            ax.set_xlim(-1, right)
            ax.set_ylim(-0.6, len(order) - 0.4)
            ax.set_yticks([rows_y[k] for k in order], [ticklabel[k] for k in order], fontsize=9.5)
            ax.grid(axis="x", color=A.GRID, lw=0.8)
            ax.set_axisbelow(True)
            for side in ("top", "right"):
                ax.spines[side].set_visible(False)
    fig.suptitle("Top: time to the run's OWN best (within its noise) = search efficiency; under each method: median best reached (x baseline).\n"
                 "Bottom: time to the near-best config = 90% of the best gain any run found (never = not reached in the budget). "
                 "Dots = runs, tick = median, dashed = plain OpenTuner (median)",
                 x=0.01, ha="left", fontsize=12, color=A.INK)
    fig.tight_layout(rect=(0, 0, 1, 0.95), h_pad=2.5)
    fig.savefig(out / "time_to_best.png", dpi=130)
    plt.close(fig)


def time_table(out, lines):
    """time_table.png (+ the same table in SUMMARY.md): per method and workload, median minutes to the run's own best
    (LLM time included), with the median best reached (x baseline) and n."""
    plt = A.plt
    cols, cells = [], {}
    for title, platform, model, since, budget in WORKLOADS:
        runs = runs_of(platform, model, since, budget)
        if not runs:
            continue
        base = st.median(r["base"] for r in runs)
        cols.append(title.split(" (")[0].replace("Qwen3.5", "Qwen"))
        for key, label, _ in methods_of(runs) + [("oneshot claude", "LLM agent", None)]:
            g = [r for r in runs if r["key"] == key]
            if not g:
                continue
            cells.setdefault(label, {})[cols[-1]] = (f"{st.median(r['t_near'] for r in g):.1f} min "
                                                     f"({st.median(r['best'] / base for r in g):.2f}x)")
    order = sorted(cells, key=lambda m: (0 if m.startswith("plain") else 2 if "search" in m else 3 if m == "LLM agent" else 1,
                                         float(m.split()[1].rstrip("%")) if m.startswith("restrict ") else 0, m))
    text = [[cells[m].get(c, "-") for c in cols] for m in order]
    fig, ax = plt.subplots(figsize=(6, 2.6))
    ax.axis("off")
    t = ax.table(cellText=text, rowLabels=order, colLabels=cols, loc="center", cellLoc="center")
    t.auto_set_font_size(False)
    t.set_fontsize(10)
    t.auto_set_column_width(list(range(-1, len(cols))))
    t.scale(1, 1.5)
    for (r, c), cell in t.get_celld().items():
        cell.set_edgecolor("#c9c7c0")
        if r == 0:
            cell.set_text_props(weight="bold")
            cell.set_height(cell.get_height() * (1.8 if any("\n" in c for c in cols) else 1))
    ax.set_title("Median time to the best config (speedup reached)", fontsize=12, weight="bold", color=A.INK, pad=18)
    fig.tight_layout()
    fig.canvas.draw()                                  # cell positions are set at draw time
    if "plain" in order:                               # underline the plain (baseline) row
        row = [cell for (r, c), cell in t.get_celld().items() if r == order.index("plain") + 1]
        x0, x1 = min(c.get_x() for c in row), max(c.get_x() + c.get_width() for c in row)
        ax.plot([x0, x1], [row[0].get_y()] * 2, color=A.INK, lw=1.6, transform=ax.transAxes, clip_on=False)
    fig.savefig(out / "time_table.png", dpi=160, bbox_inches="tight", pad_inches=0.05)
    plt.close(fig)
    lines += ["", "## Time to each run's own best per method (time_table.png)", "", "![time table](time_table.png)", "",
              "| method | " + " | ".join(c.replace("\n", " ") for c in cols) + " |", "|---" * (len(cols) + 1) + "|"]
    lines += [f"| {m} | " + " | ".join(x.replace("\n", ", ") for x in row) + " |" for m, row in zip(order, text)]


def single_runs(out, lines):
    """single-runs/: one file per comparison in PAIRS, drawn like each run's own progress.png (plot_opentune.py),
    with the two runs overlaid in their method colors."""
    import json
    plt = A.plt
    d = out / "single-runs"
    d.mkdir(exist_ok=True)
    for f in d.glob("*.png"):
        f.unlink()
    lines += ["", "## Single runs side by side (single-runs/, one comparison per file)", "",
              "Representative run = the run closest to its method's median best and median time to its own best.", "",
              "| comparison | run | method | best | best at min | evaluations | waste |", "|---|---|---|---|---|---|---|"]
    with plt.rc_context({"font.size": 14}):
        for n, (ptitle, wi, entries) in enumerate(PAIRS, start=1):
            title, platform, model, since, budget = WORKLOADS[wi]
            runs = runs_of(platform, model, since, budget)
            fig, ax = plt.subplots(figsize=(11, 4.8))
            ax.axhline(1.0, color="gray", linestyle="--", linewidth=1, label="baseline (1.0)")
            top, last, last_t, timeouts, restrict = 0, 0, 0, set(), False
            for k, (key, label, color, prefix) in enumerate(entries):
                g = [r for r in runs if r["key"] == key and (not prefix or r["run"].startswith(prefix))]
                if not g:
                    continue
                mb, mt = st.median(r["best"] for r in g), st.median(r["t_near"] for r in g)
                sb = (max(r["best"] for r in g) - min(r["best"] for r in g)) or 1
                stt = (max(r["t_near"] for r in g) - min(r["t_near"] for r in g)) or 1
                r = min(g, key=lambda r: abs(r["best"] - mb) / sb + abs(r["t_near"] - mt) / stt)
                color = color or STYLE["plain" if key == "plain" else "search" if key.startswith("search") else key.split()[1]][0]
                recs = r["rows"]
                ok = [x for x in recs if (x.get("measurement") or {}).get("ok")]
                bad = [x for x in recs if x not in ok]
                best, line = 0.0, []
                for x in recs:
                    best = max(best, x["score"])
                    line.append(best)
                ax.plot([x["elapsed_s"] / 60 for x in ok], [x["score"] for x in ok], ".", color=color, alpha=0.6)
                ax.plot([x["elapsed_s"] / 60 for x in bad], [0] * len(bad), "x", color=color)
                ax.step([0] + [x["elapsed_s"] / 60 for x in recs], [1.0] + line, where="post", color=color, lw=2, label=label)
                meta = json.loads((r["folder"] / "meta.json").read_text())
                timeouts.add((meta.get("args") or {}).get("timeout"))
                if (src := meta.get("llm_source") or {}).get("warmup_evals"):
                    t = next((x["elapsed_s"] for x in recs if x["eval"] > src["warmup_evals"]), None)
                    prev = [x["elapsed_s"] for x in recs if x["eval"] == src["warmup_evals"]]
                    ax.axvline((prev[0] if prev else t) / 60, color=color, linestyle=":", linewidth=1.5)
                    restrict = True
                peak = max(ok, key=lambda x: x["score"])
                right_half = peak["elapsed_s"] > budget / 2
                ax.annotate(f"Best: {peak['score']:.3f}x", (peak["elapsed_s"] / 60, peak["score"]),
                            xytext=(-40 if right_half else 40, 18 if k == 0 else -48), textcoords="offset points",
                            ha="right" if right_half else "left", va="center", fontsize=12, color=color,
                            bbox=dict(boxstyle="round", fc="white", ec=color, alpha=0.9),
                            arrowprops=dict(arrowstyle="-|>", color=color, lw=1.3, mutation_scale=14))
                ax.axvline(peak["elapsed_s"] / 60, color=color, linestyle="--", linewidth=1.2)
                top, last, last_t = max(top, best), max(last, recs[-1]["eval"]), max(last_t, recs[-1]["elapsed_s"] / 60)
                lines.append(f"| {ptitle} | `{r['folder'].name}` | {label} | {peak['score']:.3f} | {peak['elapsed_s'] / 60:.1f} | "
                             f"{r['evals']} | {100 * r['waste']:.0f}% |")
            ax.plot([], [], "x", color="#3a3936", label="failed / skipped" + "".join(f"\n(timeout: {t} s)" for t in timeouts if t))
            if restrict:
                ax.plot([], [], ":", color="#3a3936", lw=1.5, label="LLM restrict")
            ax.set_xlabel("tuning time (minutes)\n(including LLM time)")
            ax.set_xlim(0, max(budget / 60, last_t * 1.01))
            ax.set_ylabel("score")
            ax.set_ylim(top=top * 1.15)
            ax.grid(alpha=0.3)
            ax.legend(loc="center left", bbox_to_anchor=(1.02, 0.5), fontsize=12)
            ax.set_title(ptitle, fontsize=13)
            fig.tight_layout()
            name = f"{n}_" + "".join(c if c.isalnum() else "-" for c in ptitle).strip("-").replace("--", "-") + ".png"
            fig.savefig(d / name, dpi=120)
            plt.close(fig)


if __name__ == "__main__":
    main()
