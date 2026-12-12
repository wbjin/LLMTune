"""Results of all tuning runs of one model on one platform: a table of every run, a per-method table
(mean ± sd over repeats), and best-so-far plots.

    python testplan/analyze.py --platform windows --model Qwen3.5-0.8B-Q8_0 [--since 20261130-02] [--out <dir>]

Writes <out>/RESULTS.md and <out>/plot_*.png (default out: runs/analysis-<platform>-<model>/).

Method names: plain = plain OpenTuner; "restrict at P%" = LLM restrict at those points of the budget (old folders
without a % are "at 0%"); "search" = LLM search; "oneshot" = standalone LLM agent (run_llm_oneshot.py). A run counts in the per-method table only if its status is ok:
  INVALID     LLM search with < 80% of its LLM calls answered (Gemini free-tier quota)
  INCOMPLETE  tuning time < 95% of its budget (crash, safety cap)
  BASELINE    in-run baseline more than 3% from the median baseline of all runs: flagged but still averaged (tok/s are
              comparable; only its score / ~best band use the off baseline)
  EXCLUDED    listed in testplan/exclude.txt (folder-name prefix + reason, one per line)
"~best" = the first time a run gets within its own noise band of its best (2*sqrt(2)*sigma, sigma from the
baseline spread and the best's repetitions): how fast it gets close to its best.
"""
import argparse
import collections
import json
import re
import statistics as st
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
RUNS = HERE.parent / "runs"
COLORS = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100", "#e87ba4", "#008300"]   # validated categorical order
STYLES = ["-", "--", "-.", ":", (0, (5, 1, 1, 1)), (0, (3, 1, 1, 1, 1, 1))]
GRID, INK = "#e4e3de", "#2b2b29"

# One color per method, the same in every figure (analyze.py and summary_all.py), from the validated 8-slot
# categorical palette (blue, orange, aqua, yellow, magenta, green, violet, red): plain blue, restrict 0% orange,
# 10% magenta, 20% aqua, 35% yellow, 50% green, LLM search violet, one-shot red. Restrict called more than once:
# brown / dark teal / near-black / plum (never light gray); Gemini restrict: the Claude color of the same point, dotted.
RESTRICT = {"0%": ("#eb6834", "--"), "10%": ("#e87ba4", (0, (1, 1))), "20%": ("#1baf7a", "-."),
            "35%": ("#eda100", (0, (5, 1, 1, 1))), "50%": ("#008300", (0, (3, 1, 1, 1, 1, 1)))}
MULTI = {"0+20%": ("#8c564b", "--"), "10+20%": ("#0b6e74", "-."), "20+30%": ("#2b2b29", (0, (5, 1, 1, 1))),
         "20+50%": ("#8e2c6f", (0, (3, 1, 1, 1, 1, 1)))}     # brown, dark teal, near-black, plum (no light gray)


def style_of(label):
    """label (as made by method_of, optionally + ' + system knobs') -> (color, line style)."""
    system = label.endswith(" + system knobs")
    base = label.removesuffix(" + system knobs")
    if base == "plain OpenTuner":
        c = ("#2a78d6", "-")
    elif base.startswith("LLM search"):
        c = ("#6250d6", ":")
    elif base.startswith("LLM one-shot"):
        c = ("#e34948", (0, (5, 2)))
    elif m := re.match(r"restrict at ([\d+]+%) \((\w+)\)", base):
        pct, llm = m.groups()
        c = MULTI.get(pct, ("#2b2b29", "-")) if "+" in pct else RESTRICT.get(pct, ("#2b2b29", "-"))
        if llm != "claude":
            c = (c[0], (0, (1, 2)))
    else:
        c = ("#2b2b29", "-")
    return (c[0], ":") if system else c


UNIT = "tok/s"


def method_of(folder, platform):
    """(method key, label) from the folder name, e.g. ('restrict 20+50% claude', 'restrict at 20+50% (claude)')."""
    kind = folder.name.split(f"_{platform}_", 1)[1].rsplit("_", 1)[0]     # <ts>_llama-<model>_<platform>_<kind>_<objective>
    if kind.startswith("opentune-base"):
        return "plain", "plain OpenTuner"
    if m := re.match(r"llm-oneshot-(\w+)", kind):
        return f"oneshot {m.group(1)}", f"LLM one-shot agent ({m.group(1)})"
    if m := re.match(r"llm-search-(\w+)", kind):
        return f"search {m.group(1)}", f"LLM search ({m.group(1)})"
    if m := re.match(r"llm-restrict-(?:([\d+]+)pct-)?(\w+)", kind):
        pct = m.group(1) or "0"
        return f"restrict {pct}% {m.group(2)}", f"restrict at {pct}% ({m.group(2)})"
    return kind, kind


def load(folder, budget_s, platform):
    rows = [json.loads(l) for l in (folder / "trials.jsonl").read_text().splitlines() if l.strip()]
    ok = [r for r in rows if r.get("score")]
    ran = [r for r in rows if not (r.get("error") or "").startswith("constraint")]   # rejected configs cost ~0 s
    if not ok:
        return None
    meta = json.loads((folder / "meta.json").read_text())
    budget = meta["args"].get("budget_s") or meta["args"].get("stop_after") or budget_s
    md = next((f.read_text() for f in (folder / "llm_restrict.md", folder / "llm_restrict_1.md") if f.exists()), "")
    prompt = re.search(r"system prompt: (\S+)", md)
    prompt = Path(prompt.group(1)).stem if prompt else ("search" if "llm-search" in folder.name else "-")
    calls = [json.loads(l) for l in (folder / "llm_calls.jsonl").read_text().splitlines()] \
        if (folder / "llm_calls.jsonl").exists() else []
    best = max(ok, key=lambda r: r["score"])
    bfile = next(f for f in (folder / "baseline.json", folder / "warmup" / "baseline.json",
                             Path(str(meta["args"].get("baseline")))) if f.is_file())
    base = json.loads(bfile.read_text())["tg_tps"]
    sigma = max(base["sd"] / base["mean"], best["measurement"]["tg_tps_sd"] / best["measurement"]["tg_tps"])
    band = 2 * 2 ** 0.5 * sigma
    near = next(r for r in ok if r["score"] >= best["score"] * (1 - band))
    key, label = method_of(folder, platform)
    if folder.name.endswith("-system"):            # --allow-system: system knobs were in the space
        key, label = key + " +system", label + " + system knobs"
    run = dict(folder=folder, run=folder.name[:15], timeout=meta["args"].get("timeout"), key=key, label=label, prompt=prompt, budget=budget,
                rows=rows, base=base["mean"], evals=len(ran), rejected=len(rows) - len(ran),
                waste=sum(r["score"] < 0.5 for r in ran) / max(len(ran), 1),
                best=best["measurement"]["tg_tps"], t_best=best["elapsed_s"] / 60, t_near=near["elapsed_s"] / 60,
                band=band, last=rows[-1]["elapsed_s"] / 60,
                llm_calls=len(calls), llm_answered=sum(c["answered"] for c in calls),
                llm_min=sum(c["wall_s"] for c in calls) / 60, llm_wait_min=sum(c.get("retry_wait_s", 0) for c in calls) / 60)
    if not calls:                                   # restrict: one call per space*.json
        srcs = [json.loads(f.read_text()).get("source", {}) for f in sorted(folder.glob("space*.json"))]
        ats = next((x["restrict_at_evals"] for x in reversed(srcs) if x.get("restrict_at_evals")), None) \
            or [x["warmup_evals"] for x in srcs if x.get("warmup_evals")]
        # per restrict call after some tuning: evaluations before it (all, measured = ran without error/timeout),
        # best tok/s before it
        run["calls_at"] = [dict(evals=at, measured=sum(1 for r in rows[:at] if r.get("score") and not r.get("error")),
                                best_before=max((r["measurement"]["tg_tps"] for r in rows[:at]
                                                 if r.get("score") and not r.get("error")), default=None))
                           for at in ats]
        if srcs:
            run.update(llm_calls=len(srcs), llm_answered=len(srcs), llm_min=sum(x.get("wall_s", 0) for x in srcs) / 60,
                       llm_wait_min=sum(x.get("llm_retry_wait_s", 0) for x in srcs) / 60)
    return run


def curve(rows, grid):
    """Throughput (tg_tps: generation tok/s, or images/s) of the best config found so far at each grid time (min)."""
    rows = sorted(rows, key=lambda r: r["elapsed_s"])
    best, out, i = np.nan, [], 0
    for t in grid:
        while i < len(rows) and rows[i]["elapsed_s"] / 60 <= t:
            m = rows[i].get("measurement") or {}
            if rows[i].get("score") and m.get("tg_tps"):
                best = m["tg_tps"] if np.isnan(best) else max(best, m["tg_tps"])
            i += 1
        out.append(best)
    return np.array(out)


def plot(groups, path, title, minutes, fixed):
    """fixed: label -> color slot for methods that appear in several plots (a method keeps its color everywhere)."""
    grid = np.arange(0, minutes + 0.01, 0.25)
    fig, ax = plt.subplots(figsize=(10.5, 5.6))
    for label, runs in groups:
        color, ls = style_of(label)                 # the same color for a method in every figure
        ys = np.array([np.where(np.isnan(y := curve(r["rows"], grid)), r["base"], y) for r in runs])   # before the first result: the run's baseline
        for y in ys:
            ax.plot(grid, y, color=color, lw=1, alpha=0.25)
        ax.plot(grid, np.nanmedian(ys, axis=0), color=color, lw=2.4, ls=ls, label=f"{label} (n={len(runs)})")
    ax.set_xlim(0, minutes)
    ax.set_xlabel("tuning time (minutes)")
    ax.set_ylabel(f"{'inference' if UNIT == 'images/s' else 'generation'} throughput of the best config so far ({UNIT})")
    ax.grid(color=GRID, lw=0.8)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    ax.set_title(title + "\nthick = median of repeats, thin = individual runs", fontsize=12, color=INK, loc="left")
    ax.legend(loc="lower right", fontsize=10, framealpha=0.95, edgecolor=GRID)
    fig.tight_layout()
    fig.savefig(path, dpi=120)
    plt.close(fig)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--platform", required=True)
    p.add_argument("--model", required=True, help="model file stem, e.g. Qwen3.5-0.8B-Q8_0")
    p.add_argument("--since", default="", help="only run folders whose timestamp is >= this, e.g. 20261130-02")
    p.add_argument("--budget-s", type=float, default=1800, help="budget of the runs to compare (others are listed only)")
    p.add_argument("--llm", default="claude", help="LLM whose runs are plotted (tables list all)")
    p.add_argument("--out")
    a = p.parse_args()
    plt.rcParams.update({"font.size": 13})
    global UNIT
    out = Path(a.out) if a.out else RUNS / f"analysis-{a.platform}-{a.model}"
    out.mkdir(parents=True, exist_ok=True)

    exclude = {}
    if (HERE / "exclude.txt").exists():
        for line in (HERE / "exclude.txt").read_text().splitlines():
            if line.strip() and not line.startswith("#"):
                prefix, _, why = line.partition(" ")
                exclude[prefix] = why.strip()
    folders = [d for d in sorted(RUNS.glob(f"*_*-{a.model}_{a.platform}_*"))
               if d.name >= a.since and (d / "trials.jsonl").exists() and (d / "meta.json").exists()]
    UNIT = "images/s" if any("_onnx-" in d.name for d in folders) else "tok/s"
    runs = [r for r in (load(d, a.budget_s, a.platform) for d in folders) if r]
    med_base = st.median(r["base"] for r in runs)
    for r in runs:
        r["status"] = ("EXCLUDED: " + next(w for pre, w in exclude.items() if r["folder"].name.startswith(pre))
                       if any(r["folder"].name.startswith(pre) for pre in exclude) else
                       f"INVALID: LLM answered {r['llm_answered']}/{r['llm_calls']}" if r["llm_calls"] and r["llm_answered"] < 0.8 * r["llm_calls"] else
                       f"INCOMPLETE: {r['last']:.0f}/{r['budget'] / 60:.0f} min" if r["last"] < 0.95 * r["budget"] / 60 else
                       f"BASELINE: {r['base']:.1f} vs median {med_base:.1f}" if abs(r["base"] / med_base - 1) > 0.03 else "ok")

    lines = [f"# Results: {a.model} on {a.platform}" + (f" (runs since {a.since})" if a.since else ""), "",
             f"Generated by `testplan/analyze.py`. Throughputs are {UNIT} (generation throughput for LLMs); median in-run baseline {med_base:.1f} {UNIT}.",
             "Evaluations = configs actually benchmarked (incl. failed / timed out); rejected = configs refused by a constraint (not run, ~0 s); below 0.5x = share of the evaluations. ~best = first time within the run's own noise band of its best. Status other than ok or BASELINE: not in the per-method table (BASELINE runs are included; compare them in tok/s, their score is off).", "",
             f"Per-evaluation timeout in these runs: {', '.join(f'{t} s ({n} runs)' for t, n in sorted(collections.Counter(r['timeout'] for r in runs).items(), key=str))}.", "",
             "## Per method (status ok, budget %.0f min; mean ± sd over repeats)" % (a.budget_s / 60), "",
             f"| method | prompt | n | best {UNIT} | ~best @ min | best @ min | evaluations | rejected (constraint) | below 0.5x baseline | LLM time (min) |",
             "|---|---|---|---|---|---|---|---|---|---|"]
    fmt = lambda xs, d=1: f"{st.mean(xs):.{d}f} ± {st.stdev(xs):.{d}f}" if len(xs) > 1 else f"{xs[0]:.{d}f}"
    groups = collections.defaultdict(list)
    for r in runs:                                  # BASELINE runs count: tok/s are fine, only their score is off
        if (r["status"] == "ok" or r["status"].startswith("BASELINE")) and r["budget"] == a.budget_s:
            groups[(r["key"], r["prompt"])].append(r)
    order = lambda kv: (kv[0][0] != "plain", not kv[0][0].startswith("restrict"), kv[0][0], kv[0][1])
    for (key, prompt), g in sorted(groups.items(), key=order):
        lines.append(f"| {g[0]['label']} | {prompt} | {len(g)} | {fmt([r['best'] for r in g])} | {fmt([r['t_near'] for r in g])} "
                     f"| {fmt([r['t_best'] for r in g])} | {fmt([r['evals'] for r in g], 0)} | {fmt([r['rejected'] for r in g], 0)} | {fmt([100 * r['waste'] for r in g], 0)}% "
                     f"| {fmt([r['llm_min'] for r in g]) if g[0]['llm_calls'] else '-'} |")
    # restrict after some tuning: how many evaluations the LLM had seen at each call, per setting
    lines += ["", f"## Restrict calls: evaluations before each call (status ok or BASELINE, budget {a.budget_s / 60:.0f} min)", "",
              f"Measured = evaluations that ran without error or timeout. Speeds in {UNIT}.", "",
              "| method | n | call | evaluations before | measured before | best before call | final best |",
              "|---|---|---|---|---|---|---|"]
    for (key, prompt), g in sorted(groups.items(), key=order):
        g = [r for r in g if r.get("calls_at")]
        for k in range(max((len(r["calls_at"]) for r in g), default=0)):
            c = [(r, r["calls_at"][k]) for r in g if len(r["calls_at"]) > k]
            bb = [x["best_before"] for _, x in c if x["best_before"]]
            lines.append(f"| {g[0]['label']}{'' if prompt in ('-', 'my-prompt') else f' [{prompt}]'} | {len(c)} | {k + 1} "
                         f"| {fmt([x['evals'] for _, x in c], 0)} | {fmt([x['measured'] for _, x in c], 0)} "
                         f"| {fmt(bb) if bb else '-'} | {fmt([r['best'] for r, _ in c])} |")
    lines += ["", "Per run: " + "; ".join(f"{r['run']} {r['label']}: " + ", ".join(f"{x['measured']}/{x['evals']}" for x in r["calls_at"])
                                       for r in runs if r.get("calls_at")) + " (measured/evaluations before each call)."]
    lines += ["", "## Every run", "",
              f"| run | method | prompt | budget (min) | timeout (s) | baseline | evaluations | rejected | below 0.5x | best {UNIT} | ~best @ min (band) | best @ min | LLM calls (answered) | LLM min | API wait min | status |",
              "|" + "---|" * 16]
    for r in runs:
        lines.append(f"| {r['run']} | {r['label']} | {r['prompt']} | {r['budget'] / 60:.0f} | {r['timeout']} | {r['base']:.1f} | {r['evals']} | {r['rejected']} "
                     f"| {100 * r['waste']:.0f}% | {r['best']:.1f} | {r['t_near']:.1f} ({100 * r['band']:.1f}%) | {r['t_best']:.1f} "
                     + (f"| {r['llm_calls']} ({r['llm_answered']}) | {r['llm_min']:.1f} | {r['llm_wait_min']:.1f} " if r["llm_calls"] else "| - | - | - ")
                     + f"| {r['status']} |")

    # plots: default prompt (the most common prompt per method) only, so each line is one method
    def pick(pred, only_llm=True):
        """only_llm: plain + runs of --llm without system knobs; else pred alone decides."""
        sel = collections.defaultdict(list)
        for (key, prompt), g in groups.items():
            if pred(key) and prompt in ("-", "search", "my-prompt") and (
                    not only_llm or key == "plain" or key.endswith(" " + a.llm)):
                sel[g[0]["label"]] += g
        return sorted(sel.items(), key=lambda kv: (kv[0] != "plain OpenTuner", kv[0]))
    minutes = a.budget_s / 60
    single = lambda k: k == "plain" or (k.startswith("restrict ") and "+" not in k)
    plots = [("plot_core.png", "Plain OpenTuner vs LLM restrict (single) vs LLM search",
              lambda k: single(k) and (k == "plain" or k.split()[1] in ("0%", "20%")) or k.startswith(("search", "oneshot"))),
             ("plot_restrict_single.png", "When to restrict: one restrict call at P% of the budget", single),
             ("plot_restrict_multi.png", "Restricting more than once (reference: restrict at 20%)",
              lambda k: k.startswith("restrict ") and ("+" in k or k.split()[1] == "20%")),
             ("plot_system_knobs.png", "With and without system knobs (--allow-system)",
              lambda k: k.removesuffix(" +system") in ("plain", f"restrict 0% {a.llm}"), False),
             ("plot_llms.png", "Restrict with Claude vs Gemini",
              lambda k: k == "plain" or (k.startswith("restrict ") and "+" not in k and k.split()[1] in ("0%", "20%")), False)]
    fixed = {"plain OpenTuner": 0, f"restrict at 0% ({a.llm})": 1, f"restrict at 20% ({a.llm})": 2, f"LLM search ({a.llm})": 3, f"LLM one-shot agent ({a.llm})": 4}
    for name, title, pred, *only_llm in plots:
        sel = pick(pred, *only_llm)
        if name == "plot_llms.png" and not any("gemini" in label for label, _ in sel):
            sel = []                                                    # Claude vs Gemini needs a Gemini run
        if sum(label != "plain OpenTuner" for label, _ in sel) >= 2:     # a comparison needs 2+ methods besides plain
            who = f", {a.llm}" if only_llm in ([], [True]) else ""
            plot(sel, out / name, f"{a.model} on {a.platform}{who}: {title}", minutes, fixed)
            lines += ["", f"![{title}]({name})"]
        else:
            (out / name).unlink(missing_ok=True)                        # no stale plot from an earlier analysis
    (out / "RESULTS.md").write_text("\n".join(lines) + "\n")
    print(out / "RESULTS.md")


if __name__ == "__main__":
    main()
