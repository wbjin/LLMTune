"""Run PostgreSQL LLM restrict at chosen percentages of a measured-evaluation budget."""

import argparse
import copy
from datetime import datetime, timezone
import importlib.util
import json
import math
from pathlib import Path
import random
import signal
from statistics import median
import sys
import time

import numpy as np
import opentuner
from opentuner import ConfigurationManipulator, EnumParameter, MeasurementInterface, Result
from opentuner.tuningrunmain import TuningRunMain

# Load the existing advisor helpers under another name. The existing script
# imports opentuner/tune_postgres.py, which also has the name tune_postgres.
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "opentuner"))
from postgres_benchmark import PostgresBenchmark, SEARCH_SPACES, positive  # noqa: E402

spec = importlib.util.spec_from_file_location("pg_restrict_advisor", Path(__file__).with_name("tune_postgres.py"))
advisor = importlib.util.module_from_spec(spec)
spec.loader.exec_module(advisor)


def save(path, value):
    path.write_text(json.dumps(value, indent=2) + "\n")


def append(path, value):
    with path.open("a") as handle:
        handle.write(json.dumps(value) + "\n")


def points_from_percentages(raw, budget):
    try:
        percentages = [int(value.strip()) for value in raw.split(",")]
    except ValueError as error:
        raise ValueError("Use comma-separated integer percentages, such as 0,20,50") from error
    if not percentages or percentages != sorted(set(percentages)) or any(
            value < 0 or value >= 100 for value in percentages):
        raise ValueError("Restriction percentages must increase and lie in [0, 100)")
    points = [(value, math.ceil(value * budget / 100)) for value in percentages]
    if len({at for _, at in points}) != len(points):
        raise ValueError("Restriction percentages map to the same evaluation; use a larger budget")
    return points


class RunState:
    def __init__(self):
        self.started = time.monotonic()
        self.evaluations = 0
        self.requests = 0
        self.advisor_seconds = 0.0
        self.cache = {}
        self.trials = []
        self.phases = []
        self.restrictions = []


class PhaseTuner(MeasurementInterface):
    def __init__(self, args, benchmark, state, phase, target, fixed, reduced):
        super().__init__(args=args, project_name="postgres", program_name="pgbench", program_version="14")
        self.benchmark, self.state = benchmark, state
        self.phase, self.target = phase, target
        self.fixed, self.reduced = fixed, reduced

    def manipulator(self):
        manipulator = ConfigurationManipulator()
        for name, choices in self.reduced.items():
            manipulator.add_parameter(EnumParameter(name, choices))
        return manipulator

    def extra_convergence_criteria(self, _results):
        return self.state.evaluations >= self.target

    def run(self, desired_result, _input, _limit):
        config = {**self.fixed, **desired_result.configuration.data}
        key = tuple(config[name] for name in self.benchmark.space)
        state = self.state
        state.requests += 1
        cached = key in state.cache
        if not cached:
            trial = state.evaluations + 1
            result = self.benchmark.evaluate(config, f"trial-{trial:04d}")
            state.evaluations = trial
            record = {
                "trial": trial, "phase": self.phase, "request": state.requests,
                "config": config, "median_tps": result["median_tps"],
                "median_latency_ms": median(row["latency_ms"] for row in result["measurements"]),
                "trial_elapsed_seconds": result["elapsed_seconds"],
                "tuning_elapsed_seconds": time.monotonic() - state.started,
                "advisor_seconds_so_far": state.advisor_seconds,
                "completed_at_utc": datetime.now(timezone.utc).isoformat(),
            }
            state.cache[key] = (result, trial)
            state.trials.append(record)
            save(self.benchmark.output / f"trial-{trial:04d}" / "result.json", {**result, **record})
            append(self.benchmark.output / "trials.jsonl", record)
            best = max(state.trials, key=lambda item: item["median_tps"])
            save(self.benchmark.output / "best-config.json", best["config"])
        result, trial = state.cache[key]
        append(self.benchmark.output / "requests.jsonl", {
            "request": state.requests, "trial": trial, "phase": self.phase,
            "cached": cached, "median_tps": result["median_tps"],
            "tuning_elapsed_seconds": time.monotonic() - state.started,
        })
        save(self.benchmark.output / "search-counts.json", {
            "adapter_requests": state.requests, "unique_evaluations": state.evaluations,
            "cached_requests": state.requests - state.evaluations,
        })
        return Result(time=1.0 / result["median_tps"])

    def save_final_config(self, configuration):
        save(self.benchmark.output / self.phase / "phase-best-config.json",
             {**self.fixed, **configuration.data})


def compatible(config, fixed, reduced):
    return all(config[name] == value for name, value in fixed.items()) and all(
        config[name] in choices for name, choices in reduced.items())


def run_phase(args, benchmark, state, target, fixed, reduced):
    if state.evaluations == target:
        return
    remaining = target - state.evaluations
    possible = math.prod(len(choices) for choices in reduced.values())
    already = sum(compatible(row["config"], fixed, reduced) for row in state.trials)
    if possible - already < remaining:
        raise RuntimeError(f"Restricted space has only {possible - already} new configurations "
                           f"for {remaining} remaining evaluations in this phase")
    phase = f"phase-{len(state.phases) + 1:02d}"
    folder = benchmark.output / phase
    folder.mkdir()
    phase_args = copy.copy(args)
    phase_args.database = "sqlite:///" + str(folder / "search.db")
    phase_args.test_limit = 0  # The callback stops after distinct database evaluations.
    phase_args.seed_configuration = []
    legal_prior = [row for row in state.trials if compatible(row["config"], fixed, reduced)]
    if legal_prior:
        best_prior = max(legal_prior, key=lambda row: row["median_tps"])
        seed = {name: best_prior["config"][name] for name in reduced}
        seed_path = folder / "seed.json"
        save(seed_path, seed)
        phase_args.seed_configuration = [str(seed_path)]
    start_evaluations, start_requests = state.evaluations, state.requests
    started = time.monotonic()
    tuner = PhaseTuner(phase_args, benchmark, state, phase, target, fixed, reduced)
    runner = TuningRunMain(tuner, phase_args)
    runner.main()
    summary = {
        "phase": phase, "started_after_evaluations": start_evaluations,
        "target_evaluations": target, "completed_evaluations": state.evaluations,
        "adapter_requests": state.requests - start_requests,
        "optimizer_requests": runner.search_driver.test_count,
        "elapsed_seconds": time.monotonic() - started,
        "fixed": fixed, "ranges": reduced,
        "seed": phase_args.seed_configuration,
        "status": "complete" if state.evaluations == target else "incomplete",
    }
    state.phases.append(summary)
    save(folder / "phase-summary.json", summary)
    save(benchmark.output / "phases.json", state.phases)
    if state.evaluations != target:
        raise RuntimeError(f"{phase} stopped at {state.evaluations}/{target} distinct evaluations")


def get_advice(args, benchmark, state, point, index):
    percent, at = point
    folder = benchmark.output / f"advice-{index:02d}"
    folder.mkdir()
    ctx = advisor.context(benchmark, args)
    ctx.pop("search_budget_requests", None)
    ctx["search_budget_evaluations"] = args.evaluation_limit
    ctx["restriction_point"] = {"percent": percent, "after_evaluations": at}
    ctx["remaining_evaluations"] = args.evaluation_limit - state.evaluations
    ctx["prior_trials"] = [*ctx["prior_trials"], *state.trials]
    if args.advice_file:
        raw = args.advice_file[index - 1].read_text()
        (folder / "response.json").write_text(raw)
        answer, advisor_s = json.loads(raw), 0.0
        advisor.write_request(ctx, benchmark.space, folder, args.prompt_file)
    else:
        answer, advisor_s = advisor.call_advisor(ctx, benchmark.space, folder, args)
    fixed, reduced = advisor.validate_advice(answer, benchmark.space)
    state.advisor_seconds += advisor_s
    event = {
        "call": index, "percent": percent, "at_evaluations": state.evaluations,
        "tuning_elapsed_seconds": time.monotonic() - state.started,
        "advisor_seconds": advisor_s, "fixed": fixed, "ranges": reduced,
        "completed_at_utc": datetime.now(timezone.utc).isoformat(),
    }
    state.restrictions.append(event)
    save(folder / "space.json", {**event, "original": benchmark.space, "advice": answer})
    save(benchmark.output / "space.json", {**event, "original": benchmark.space, "advice": answer})
    append(benchmark.output / "restriction-events.jsonl", event)
    print(f"Restriction {index}: {percent}% after {at} evaluations; "
          f"{len(fixed)} fixed, {len(reduced)} searchable knobs", flush=True)
    return fixed, reduced


def interrupted(signum, _frame):
    raise KeyboardInterrupt(f"Received signal {signum}")


def main():
    parser = opentuner.default_argparser()
    parser.add_argument("--fast", action="store_true")
    for name in ("duration", "warmup", "repeats", "scale"):
        parser.add_argument(f"--{name}", type=positive)
    parser.add_argument("--search-space", choices=SEARCH_SPACES, default="challenging")
    parser.add_argument("--search-seed", type=int, default=1)
    parser.add_argument("--evaluation-limit", type=positive, required=True)
    parser.add_argument("--restrict-at", default="0",
                        help="Increasing percentages of measured evaluations, e.g. 0 or 20,50")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--history", type=Path)
    parser.add_argument("--profile", type=Path)
    parser.add_argument("--prompt-file", type=Path, default=Path(__file__).with_name("phased_prompt.txt"))
    parser.add_argument("--advice-file", type=Path, action="append",
                        help="Replay one saved answer per restriction point; repeat in order")
    parser.add_argument("--llm", choices=("codex", "claude"), default="codex")
    parser.add_argument("--codex-command", default="codex")
    parser.add_argument("--codex-model", default=advisor.DEFAULT_CODEX_MODEL)
    parser.add_argument("--codex-reasoning", choices=("low", "medium", "high", "xhigh", "max"),
                        default=advisor.DEFAULT_CODEX_REASONING)
    parser.add_argument("--claude-command", default="claude")
    parser.add_argument("--claude-model", default=advisor.DEFAULT_CLAUDE_MODEL)
    parser.add_argument("--claude-effort", choices=("low", "medium", "high", "max"),
                        default=advisor.DEFAULT_CLAUDE_EFFORT)
    parser.add_argument("--advisor-timeout", type=positive,
                        help="Seconds per LLM call (default: Codex 180, Claude 1800)")
    parser.set_defaults(parallelism=1, test_limit=None)
    args = parser.parse_args()
    if args.advisor_timeout is None:
        args.advisor_timeout = 1800 if args.llm == "claude" else 180
    defaults = (30, 5, 1, 10) if args.fast else (600, 120, 3, 100)
    for name, default in zip(("duration", "warmup", "repeats", "scale"), defaults):
        if getattr(args, name) is None:
            setattr(args, name, default)
    if args.parallelism != 1 or args.parallel_compile or args.pipelining:
        parser.error("Only serial, non-pipelined evaluation is supported")
    if args.test_limit is not None or args.stop_after is not None:
        parser.error("Use --evaluation-limit for the shared database measurement budget")
    if args.seed_configuration:
        parser.error("External seed configurations are not supported for phased runs")
    try:
        points = points_from_percentages(args.restrict_at, args.evaluation_limit)
    except ValueError as error:
        parser.error(str(error))
    if args.advice_file and len(args.advice_file) != len(points):
        parser.error("Provide one --advice-file per restriction point")
    args.test_limit = 0
    random.seed(args.search_seed)
    np.random.seed(args.search_seed)
    signal.signal(signal.SIGTERM, interrupted)
    output = (args.output or Path(time.strftime("llm-restrict-phased-results-%Y%m%d-%H%M%S"))).resolve()
    if output.exists():
        parser.error(f"Output already exists: {output}")
    benchmark = PostgresBenchmark(output, args.duration, args.warmup, args.repeats,
                                  args.scale, reuse_dataset=False, search_space=args.search_space)
    with benchmark.session():
        state = RunState()
        save(output / "arguments.json", {name: str(value) if isinstance(value, Path) else
             [str(item) for item in value] if name == "advice_file" and value else value
             for name, value in vars(args).items()})
        save(output / "search-space.json", benchmark.space)
        status = "incomplete"
        try:
            if points[0][1] > 0:
                run_phase(args, benchmark, state, points[0][1], {}, benchmark.space)
            for index, point in enumerate(points, 1):
                fixed, reduced = get_advice(args, benchmark, state, point, index)
                target = points[index][1] if index < len(points) else args.evaluation_limit
                run_phase(args, benchmark, state, target, fixed, reduced)
            status = "complete"
        finally:
            save(output / "search-summary.json", {
                "status": status, "evaluation_budget": args.evaluation_limit,
                "unique_evaluations": state.evaluations, "adapter_requests": state.requests,
                "optimizer_requests": sum(item["optimizer_requests"] for item in state.phases),
                "llm": args.llm,
                "advisor_calls": len(state.restrictions),
                "advisor_seconds": state.advisor_seconds,
                "elapsed_seconds": time.monotonic() - state.started,
                "restriction_points": state.restrictions,
            })
    print(f"Results: {output}")


if __name__ == "__main__":
    main()
