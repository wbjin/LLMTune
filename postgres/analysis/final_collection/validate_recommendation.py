"""Independently retest default, LLM-restrict 10%, and OpenTuner configurations.

Use the same fast pgbench protocol as search. Each of the six permutations of
the three candidates is run once so every candidate appears twice in each
position. The benchmark session restores the original PostgreSQL settings.
"""

import argparse
from datetime import datetime, timezone
import itertools
import json
from pathlib import Path
import statistics
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "opentuner"))
from postgres_benchmark import PostgresBenchmark  # noqa: E402


NAMES = ("default", "llm_restrict_10", "opentuner")


def write_json(path, value):
    path.write_text(json.dumps(value, indent=2) + "\n")


def summarize(samples, status, started):
    by_name = {name: [row["tps"] for row in samples if row["name"] == name]
               for name in NAMES}
    stats = {name: {"n": len(values), "median_tps": statistics.median(values),
                    "mean_tps": statistics.mean(values), "min_tps": min(values),
                    "max_tps": max(values),
                    "sd_tps": statistics.stdev(values) if len(values) > 1 else None}
             for name, values in by_name.items() if values}
    paired = {}
    for name in NAMES[1:]:
        differences = []
        for order in range(1, 7):
            current = next((r["tps"] for r in samples if r["round"] == order
                            and r["name"] == name), None)
            default = next((r["tps"] for r in samples if r["round"] == order
                            and r["name"] == "default"), None)
            if current is not None and default is not None:
                differences.append(current - default)
        if differences:
            paired[name] = {"differences_tps": differences,
                            "mean_difference_tps": statistics.mean(differences),
                            "median_difference_tps": statistics.median(differences)}
    return {"status": status, "elapsed_seconds": time.monotonic() - started,
            "samples": len(samples), "statistics": stats, "paired_vs_default": paired}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--configs", type=Path, default=Path(__file__).with_name("validation-configs.json"))
    parser.add_argument("--output", type=Path,
                        default=Path(time.strftime("validation-results-%Y%m%d-%H%M%S")))
    args = parser.parse_args()
    configs = json.loads(args.configs.read_text())
    if set(configs) != set(NAMES):
        parser.error(f"Config file must contain exactly {NAMES}")
    order = list(itertools.permutations(NAMES))
    benchmark = PostgresBenchmark(args.output.resolve(), 30, 5, 1, 10,
                                  reuse_dataset=False, search_space="challenging")
    for name, config in configs.items():
        if set(config) != set(benchmark.space) or any(
                config[knob] not in choices for knob, choices in benchmark.space.items()):
            parser.error(f"{name} contains an illegal or incomplete configuration")
    if args.output.exists():
        parser.error(f"Output already exists: {args.output}")
    with benchmark.session():
        write_json(benchmark.output / "validation-plan.json", {
            "benchmark": {"scale": 10, "warmup_s": 5, "duration_s": 30,
                          "repetitions": 1, "clients": 16, "threads": 4},
            "configs": configs, "round_orders": order})
        initial = json.loads((benchmark.output / "initial-settings.json").read_text())
        if any(initial[name] != value for name, value in configs["default"].items()):
            raise RuntimeError("Current PostgreSQL settings differ from saved default")
        samples = []
        started = time.monotonic()
        status = "incomplete"
        try:
            for round_num, permutation in enumerate(order, 1):
                for position, name in enumerate(permutation, 1):
                    label = f"round-{round_num:02d}-position-{position}-{name}"
                    result = benchmark.evaluate(configs[name], label)
                    row = {"round": round_num, "position": position, "name": name,
                           "tps": result["median_tps"], "trial_elapsed_seconds":
                           result["elapsed_seconds"],
                           "validation_elapsed_seconds": time.monotonic() - started,
                           "completed_at_utc": datetime.now(timezone.utc).isoformat()}
                    samples.append(row)
                    with (benchmark.output / "samples.jsonl").open("a") as handle:
                        handle.write(json.dumps(row) + "\n")
                    print(f"{len(samples)}/18 {name}: {row['tps']:.1f} TPS", flush=True)
            status = "complete"
        finally:
            write_json(benchmark.output / "validation-summary.json",
                       summarize(samples, status, started))
    print(f"Results: {benchmark.output}")


if __name__ == "__main__":
    main()
