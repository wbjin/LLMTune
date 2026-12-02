"""Compare two experiment trajectories, including when each found its best result.

Inputs may be PostgreSQL/OpenTuner run directories with trial-*/result.json,
CSV files with trial and metric columns, or JSONL files with trial/eval and the
metric. A run directory containing trials.jsonl is also accepted.

Example (from postgres/):
    uv run --with matplotlib plot_experiment_comparison.py \
        hidden/llm-restrict-results-20261202-093506 \
        hidden/opentuner-results-20261202-110041 \
        --label-a 'LLM restrict' --label-b 'Plain OpenTuner' \
        --output comparison.png
"""

import argparse
import csv
import json
import math
from pathlib import Path
import re
import sys


def metric_value(record, metric):
    """Read a metric, allowing dotted JSON paths such as measurement.tps."""
    if metric in record:
        return record[metric]
    value = record
    for part in metric.split("."):
        value = value[part]
    return value


def load_jsonl(path, metric):
    rows = []
    for number, line in enumerate(path.read_text().splitlines(), 1):
        if not line.strip():
            continue
        record = json.loads(line)
        trial = record.get("trial", record.get("eval"))
        if trial is None:
            raise ValueError(f"{path}:{number}: missing trial or eval")
        rows.append((trial, metric_value(record, metric)))
    return rows


def load_csv(path, metric):
    with path.open(newline="") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames or "trial" not in reader.fieldnames:
            raise ValueError(f"{path}: CSV needs a trial column")
        if metric not in reader.fieldnames:
            raise ValueError(f"{path}: CSV needs a {metric} column")
        return [(row["trial"], row[metric]) for row in reader]


def load_run(path, metric):
    folders = []
    for folder in path.iterdir():
        match = re.fullmatch(r"trial-(\d+)", folder.name)
        if folder.is_dir() and match:
            folders.append((int(match.group(1)), folder))
    if not folders:
        history = path / "trials.jsonl"
        if history.is_file():
            return load_jsonl(history, metric)
        raise ValueError(f"{path}: no trial-*/result.json or trials.jsonl found")
    rows = []
    for trial, folder in sorted(folders):
        result = folder / "result.json"
        if not result.is_file():
            print(f"Skipping incomplete or failed trial: {folder}", file=sys.stderr)
            continue
        rows.append((trial, metric_value(json.loads(result.read_text()), metric)))
    return rows


def load_experiment(path, metric):
    if path.is_dir():
        raw = load_run(path, metric)
    elif path.is_file() and path.suffix == ".csv":
        raw = load_csv(path, metric)
    elif path.is_file() and path.suffix == ".jsonl":
        raw = load_jsonl(path, metric)
    else:
        raise ValueError(f"{path}: expected a run directory, .csv, or .jsonl file")
    rows = []
    for trial, value in raw:
        try:
            trial_num = int(trial)
            score = float(value)
        except (TypeError, ValueError) as error:
            raise ValueError(f"{path}: invalid trial or {metric}: {trial!r}, {value!r}") from error
        if trial_num < 1 or not math.isfinite(score):
            raise ValueError(f"{path}: trial must be positive and {metric} must be finite")
        rows.append((trial_num, score))
    rows.sort()
    if not rows:
        raise ValueError(f"{path}: no completed trials")
    if len({trial for trial, _ in rows}) != len(rows):
        raise ValueError(f"{path}: duplicate trial numbers")
    return rows


def draw(series, labels, metric, ylabel, title, lower_is_better, output):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        from matplotlib.ticker import MaxNLocator
    except ImportError as error:
        raise RuntimeError("matplotlib is required; run with 'uv run --with matplotlib'") from error

    colors = ("#2563eb", "#d97706")
    measured_label = "TPS" if metric == "median_tps" else metric
    fig, ax = plt.subplots(figsize=(11.6, 6.2))
    fig.subplots_adjust(left=0.10, right=0.98, top=0.87, bottom=0.20)
    for index, (rows, label, color) in enumerate(zip(series, labels, colors)):
        trials, values = zip(*rows)
        running, current = [], None
        for value in values:
            current = value if current is None else (min(current, value) if lower_is_better else max(current, value))
            running.append(current)
        best_value = min(values) if lower_is_better else max(values)
        best_index = values.index(best_value)  # first trial to achieve the best
        ax.scatter(trials, values, s=28, color=color, alpha=0.45,
                   label=f"{label}: measured {measured_label}", zorder=2)
        ax.step(trials, running, where="post", color=color, linewidth=2.6,
                label=f"{label}: best so far", zorder=3)
        ax.scatter([trials[best_index]], [best_value], s=210, marker="*",
                   color=color, edgecolor="white", linewidth=1.1, zorder=5)
        offset = (14, 26) if index == 0 else (-14, -34)
        ax.annotate(f"{label} best\ntrial {trials[best_index]}: {best_value:.2f}",
                    (trials[best_index], best_value), xytext=offset,
                    textcoords="offset points", fontsize=9, fontweight="bold",
                    color=color, ha="left" if index == 0 else "right",
                    va="bottom" if index == 0 else "top",
                    bbox={"boxstyle": "round,pad=0.3", "facecolor": "white",
                          "edgecolor": color, "alpha": 0.95},
                    arrowprops={"arrowstyle": "-", "color": color, "linewidth": 1.2})

    all_values = [value for rows in series for _, value in rows]
    span = max(all_values) - min(all_values)
    padding = max(span * 0.14, abs(max(all_values)) * 0.01, 0.01)
    ax.set_ylim(min(all_values) - padding, max(all_values) + padding)
    ax.set_xlim(0, max(trial for rows in series for trial, _ in rows) + 1)
    ax.xaxis.set_major_locator(MaxNLocator(integer=True, nbins=13))
    ax.set_title(title, fontsize=15, fontweight="bold", loc="left", pad=14)
    ax.set_xlabel("Trial number", fontsize=11, labelpad=8)
    ax.set_ylabel(ylabel, fontsize=11)
    ax.grid(True, axis="y", color="#d1d5db", linewidth=0.8)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(loc="lower right", ncol=2, fontsize=8.7, framealpha=0.95)
    fig.text(0.10, 0.055,
             "Points are completed trials; step lines show when each run first reached its best observed result.",
             fontsize=8.5, color="#4b5563")
    output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output, dpi=180, facecolor="white")
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("experiment_a", type=Path)
    parser.add_argument("experiment_b", type=Path)
    parser.add_argument("--label-a", help="Legend label for the first experiment")
    parser.add_argument("--label-b", help="Legend label for the second experiment")
    parser.add_argument("--metric", default="median_tps",
                        help="Result field or dotted JSON path (default: median_tps)")
    parser.add_argument("--ylabel", help="Y-axis label (default: TPS for median_tps)")
    parser.add_argument("--title", help="Plot title")
    parser.add_argument("--lower-is-better", action="store_true",
                        help="Track the minimum instead of the maximum")
    parser.add_argument("--output", type=Path, required=True,
                        help="Output .png, .svg, or .pdf file")
    args = parser.parse_args()
    if args.output.suffix.lower() not in (".png", ".svg", ".pdf"):
        parser.error("--output must end in .png, .svg, or .pdf")
    try:
        series = [load_experiment(path, args.metric)
                  for path in (args.experiment_a, args.experiment_b)]
        labels = (args.label_a or args.experiment_a.name,
                  args.label_b or args.experiment_b.name)
        draw(series, labels, args.metric,
             args.ylabel or ("Transactions per second (TPS)" if args.metric == "median_tps" else args.metric),
             args.title or f"Experiment comparison: {args.metric}",
             args.lower_is_better, args.output)
    except (OSError, ValueError, KeyError, TypeError, RuntimeError) as error:
        parser.error(str(error))
    for label, rows in zip(labels, series):
        trial, value = (min(rows, key=lambda row: row[1]) if args.lower_is_better
                        else max(rows, key=lambda row: row[1]))
        print(f"{label}: {len(rows)} completed trials; best at trial {trial}: {value:.2f}")
    print(f"Wrote {args.output}")


if __name__ == "__main__":
    main()
