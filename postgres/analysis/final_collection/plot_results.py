"""Recreate the AI-workload report views for the PostgreSQL fast-mode runs.

Run from any directory: python3 plot_results.py [--hidden PATH] [--output PATH]
The default input is postgres/hidden and output is this script's directory.
"""

import argparse
import csv
import json
import math
from pathlib import Path
import re
from statistics import mean

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Patch


METHODS = [
    ("opentuner", "plain", "#2878c7"),
    ("llm-restrict-0", "restrict 0%", "#ec6b32"),
    ("llm-restrict-10", "restrict 10%", "#dc77a0"),
    ("llm-restrict-20", "restrict 20%", "#1daa82"),
    ("llm-restrict-35", "restrict 35%", "#e9a400"),
    ("llm-restrict-50", "restrict 50%", "#168a0a"),
    ("llm-search", "LLM search", "#6554cb"),
]


def read_baseline(hidden):
    values = []
    for path in sorted((hidden / "baseline").glob("measure-*.log")):
        match = re.search(r"^tps = ([\d.]+)", path.read_text(), re.M)
        if not match:
            raise ValueError(f"Missing TPS in {path}")
        values.append(float(match.group(1)))
    if not values:
        raise ValueError("No baseline measurement logs found")
    return mean(values), values


def read_run(hidden, name, baseline):
    folder = hidden / name
    summary = json.loads((folder / "search-summary.json").read_text())
    args = json.loads((folder / "arguments.json").read_text())
    trials = [json.loads(line) for line in (folder / "trials.jsonl").read_text().splitlines()
              if line.strip()]
    if summary["status"] != "complete" or len(trials) != 50:
        raise ValueError(f"Expected 50 completed evaluations in {folder}")
    if (args["duration"], args["warmup"], args["repeats"], args["scale"],
            args["search_space"]) != (30, 5, 1, 10, "challenging"):
        raise ValueError(f"Run does not use the comparable fast protocol: {folder}")
    if [row["trial"] for row in trials] != list(range(1, 51)):
        raise ValueError(f"Trial numbering is incomplete: {folder}")
    for row in trials:
        elapsed = row.get("search_elapsed_seconds", row.get("tuning_elapsed_seconds"))
        if elapsed is None:
            raise ValueError(f"Missing cumulative time in {folder}, trial {row['trial']}")
        row["plot_minutes"] = elapsed / 60
        row["plot_score"] = row["median_tps"] / baseline
    if any(b["plot_minutes"] <= a["plot_minutes"] for a, b in zip(trials, trials[1:])):
        raise ValueError(f"Nonincreasing trial times in {folder}")
    best = max(trials, key=lambda row: row["median_tps"])
    failed = len(list(folder.glob("trial-*/failure.json")))
    wasted_low = sum(row["median_tps"] < 0.5 * baseline for row in trials)
    return {"folder": folder, "summary": summary, "trials": trials, "best": best,
            "failed": failed, "wasted_low": wasted_low, "wasted": failed + wasted_low,
            "useful": len(trials) - wasted_low}


def write_metrics(output, runs, baseline):
    columns = ["method", "baseline_mean_tps", "evaluations", "best_trial", "best_tps",
               "best_over_baseline", "minutes_to_best", "run_minutes", "useful_evaluations",
               "wasted_evaluations", "low_tps_evaluations", "failed_evaluations",
               "llm_calls", "llm_seconds", "recovery_calls", "restriction_after_evaluations"]
    with (output / "metrics.csv").open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        for name, label, _ in METHODS:
            run = runs[name]
            summary, best = run["summary"], run["best"]
            points = summary.get("restriction_points") or []
            writer.writerow({"method": label, "baseline_mean_tps": round(baseline, 6),
                             "evaluations": len(run["trials"]), "best_trial": best["trial"],
                             "best_tps": round(best["median_tps"], 6),
                             "best_over_baseline": round(best["plot_score"], 6),
                             "minutes_to_best": round(best["plot_minutes"], 6),
                             "run_minutes": round(summary["elapsed_seconds"] / 60, 6),
                             "useful_evaluations": run["useful"],
                             "wasted_evaluations": run["wasted"],
                             "low_tps_evaluations": run["wasted_low"],
                             "failed_evaluations": run["failed"],
                             "llm_calls": summary.get("llm_calls", summary.get("advisor_calls", 0)),
                             "llm_seconds": round(summary.get("advisor_seconds", 0), 6),
                             "recovery_calls": summary.get("recovery_calls", 0),
                             "restriction_after_evaluations":
                                 points[0]["at_evaluations"] if points else ""})


def trajectory_panel(ax, plain, guided, label, color, x_max, y_min, y_max, baseline):
    ax.axhline(baseline, color="#888888", linestyle="--", linewidth=1, zorder=1)
    for run, line_color in ((plain, "#2878c7"), (guided, color)):
        rows = run["trials"]
        xs = [row["plot_minutes"] for row in rows]
        ys = [row["median_tps"] for row in rows]
        best_so_far = []
        current = -math.inf
        for tps in ys:
            current = max(current, tps)
            best_so_far.append(current)
        visible = [(x, y) for x, y in zip(xs, ys) if y >= y_min]
        clipped = [x for x, y in zip(xs, ys) if y < y_min]
        if visible:
            ax.scatter([x for x, _ in visible], [y for _, y in visible],
                       color=line_color, s=13, alpha=0.45, zorder=2)
        if clipped:
            ax.scatter(clipped, [y_min + 8] * len(clipped), marker="v", color=line_color,
                       s=20, alpha=0.65, zorder=2)
        ax.step(xs, best_so_far, where="post", color=line_color, linewidth=2.0, zorder=3)
        best = run["best"]
        ax.axvline(best["plot_minutes"], color=line_color, linestyle="--",
                   linewidth=0.9, alpha=0.9, zorder=1)
    ax.set_xlim(0, x_max)
    ax.set_ylim(y_min, y_max)
    ax.set_title(f"plain vs {label}", fontsize=12, pad=8)
    ax.grid(color="#dddddd", linewidth=0.6, alpha=0.8)
    ax.text(0.97, 0.95,
            f"Best: {guided['best']['median_tps']:,.0f} TPS at {guided['best']['plot_minutes']:.1f} min",
            transform=ax.transAxes, ha="right", va="top", fontsize=9, color=color,
            bbox={"facecolor": "white", "edgecolor": color, "alpha": 0.94, "pad": 3})


def draw_trajectories(output, runs, baseline):
    plain = runs["opentuner"]
    guided = METHODS[1:]
    x_max = math.ceil(max(run["summary"]["elapsed_seconds"] for run in runs.values()) / 600) * 10
    y_min = 7200
    y_max = math.ceil(max(row["median_tps"] for run in runs.values()
                          for row in run["trials"]) / 100) * 100 + 50
    fig, axes = plt.subplots(3, 2, figsize=(12.5, 12.0), sharex=True, sharey=True,
                             constrained_layout=True)
    for ax, (name, label, color) in zip(axes.flat, guided):
        trajectory_panel(ax, plain, runs[name], label, color, x_max, y_min, y_max, baseline)
    for ax in axes[-1]:
        ax.set_xlabel("Tuning time (minutes, including LLM time)")
    for ax in axes[:, 0]:
        ax.set_ylabel("Transactions per second (TPS)")
    legend = [Line2D([0], [0], color="#888888", linestyle="--",
                     label=f"baseline ({baseline:,.0f} TPS)"),
              Line2D([0], [0], color="#2878c7", linewidth=2, label="plain")]
    legend += [Line2D([0], [0], color=color, linewidth=2, label=label)
               for _, label, color in guided]
    legend += [Line2D([0], [0], marker="v", color="#555555", linestyle="None",
                      label=f"trial below {y_min:,} TPS")]
    fig.legend(handles=legend, loc="outside upper center", ncol=4, frameon=False,
               bbox_to_anchor=(0.5, 1.06))
    fig.suptitle("PostgreSQL 14 pgbench: search progress", fontsize=18, fontweight="bold")
    fig.text(0.5, -0.015,
             f"Zoomed raw TPS; triangles mark trials below {y_min:,} TPS. "
             "Dots = measured trials; steps = best so far; vertical lines = time of each run's best.",
             ha="center", fontsize=9, color="#555555")
    for ext in ("png", "pdf"):
        fig.savefig(output / f"trajectories.{ext}", dpi=220, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def draw_time_table(output, runs):
    rows = []
    for name, label, _ in METHODS:
        best = runs[name]["best"]
        rows.append([label, f"{best['plot_minutes']:.1f} min", f"{best['plot_score']:.3f}×",
                     f"{best['median_tps']:,.1f}", str(best["trial"]),
                     f"{runs[name]['summary']['elapsed_seconds'] / 60:.1f} min"])
    fig, ax = plt.subplots(figsize=(10.2, 4.8))
    ax.axis("off")
    table = ax.table(cellText=rows,
                     colLabels=["Method", "Time to best", "Speedup", "Best TPS", "Trial", "Run time"],
                     cellLoc="center", colLoc="center", loc="center",
                     colWidths=[0.23, 0.16, 0.14, 0.17, 0.10, 0.17])
    table.auto_set_font_size(False)
    table.set_fontsize(11)
    table.scale(1, 2.0)
    for (i, j), cell in table.get_celld().items():
        cell.set_edgecolor("#c5c5c5")
        if i == 0:
            cell.set_facecolor("#e9eef4")
            cell.set_text_props(weight="bold")
        elif i % 2 == 0:
            cell.set_facecolor("#f7f8fa")
        if j == 0 and i > 0:
            cell.get_text().set_ha("left")
    ax.set_title("Time to best observed configuration", fontsize=17, fontweight="bold", pad=15)
    fig.text(0.5, 0.05, "One run per method; these are observed times, not medians across runs.",
             ha="center", fontsize=9.5, color="#555555")
    for ext in ("png", "pdf"):
        fig.savefig(output / f"time_to_best.{ext}", dpi=220, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def draw_evaluations(output, runs, baseline):
    fig, ax = plt.subplots(figsize=(10.2, 4.6), constrained_layout=True)
    ordered = list(reversed(METHODS))
    for i, (name, label, color) in enumerate(ordered):
        run = runs[name]
        ax.barh(i, run["useful"], color=color, height=0.70)
        ax.barh(i, run["wasted"], left=run["useful"], color="#777777", height=0.70)
        ax.text(run["useful"] + run["wasted"] + 0.5, i,
                f"{run['useful'] + run['wasted']} ({run['wasted']} wasted)",
                va="center", fontsize=10)
    ax.set_yticks(range(len(ordered)), [label for _, label, _ in ordered])
    ax.set_xlim(0, 65)
    ax.set_xlabel("Evaluations per run")
    ax.set_title("Useful and wasted evaluations", fontsize=17, fontweight="bold", pad=15)
    ax.grid(axis="x", color="#dddddd", linewidth=0.7)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)
    fig.legend(handles=[Patch(facecolor="#2878c7", label="useful"),
                        Patch(facecolor="#777777", label="wasted")],
               loc="outside upper right", frameon=False)
    fig.text(0.5, -0.03,
             f"Wasted = TPS below 0.5× baseline ({0.5 * baseline:,.0f} TPS), or failed pgbench evaluation. "
             "Rejected LLM proposals are calls, not evaluations.",
             ha="center", fontsize=9, color="#555555")
    for ext in ("png", "pdf"):
        fig.savefig(output / f"evaluations.{ext}", dpi=220, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hidden", type=Path,
                        default=Path(__file__).resolve().parents[2] / "hidden")
    parser.add_argument("--output", type=Path, default=Path(__file__).resolve().parent)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    baseline, _ = read_baseline(args.hidden)
    runs = {name: read_run(args.hidden, name, baseline) for name, _, _ in METHODS}
    first = json.loads((args.hidden / "baseline" / "initial-settings.json").read_text())
    if any(json.loads((args.hidden / name / "initial-settings.json").read_text()) != first
           for name, _, _ in METHODS):
        raise ValueError("The runs did not start from identical PostgreSQL settings")
    write_metrics(args.output, runs, baseline)
    draw_trajectories(args.output, runs, baseline)
    draw_time_table(args.output, runs)
    draw_evaluations(args.output, runs, baseline)
    print(f"Wrote figures and metrics to {args.output}")


if __name__ == "__main__":
    main()
