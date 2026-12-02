"""One LLM space restriction, followed by the existing PostgreSQL benchmark."""

import json
import os
from pathlib import Path
import platform
import random
import shutil
import signal
import subprocess
import sys
import tempfile
import time

import numpy as np
import opentuner
from opentuner import ConfigurationManipulator, EnumParameter, MeasurementInterface, Result
from opentuner.tuningrunmain import TuningRunMain

# Reuse the benchmark and its safety/restore protocol without changing that code.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "opentuner"))
from postgres_benchmark import PostgresBenchmark, SEARCH_SPACES, positive  # noqa: E402
from tune_postgres import interrupted  # noqa: E402

KNOB_NOTES = {
    "shared_buffers": "PostgreSQL buffer cache; larger values consume RAM.",
    "max_wal_size": "WAL size before checkpoint pressure; larger values use disk.",
    "wal_compression": "Compress full-page WAL images, trading CPU for less I/O.",
    "commit_delay": "Microseconds to wait for possible group commit.",
    "commit_siblings": "Minimum active transactions for commit_delay to apply.",
    "min_wal_size": "Minimum WAL retained for reuse.",
    "wal_buffers": "Shared memory used to buffer WAL writes.",
    "checkpoint_timeout": "Maximum time between automatic checkpoints.",
    "checkpoint_completion_target": "Fraction of checkpoint interval for spreading writes.",
    "bgwriter_delay": "Delay between background writer rounds.",
    "bgwriter_lru_maxpages": "Maximum buffers written in a background writer round.",
    "bgwriter_lru_multiplier": "Multiplier for estimated background writer demand.",
    "wal_writer_delay": "Delay between WAL writer flushes.",
}


def context(benchmark, args):
    """The exact workload and legal space presented to the LLM."""
    return {
        "objective": "Maximize median pgbench transactions per second (TPS).",
        "workload": {"postgresql_version": "14", "pgbench": "TPC-B-like read/write",
                     "query_mode": "simple", "clients": 16, "threads": 4,
                     "scale": args.scale, "duration_s": args.duration,
                     "warmup_s": args.warmup, "repetitions": args.repeats,
                     "dataset_rebuilt_each_repetition": True},
        "host": {"machine": platform.machine(), "cpu_count": os.cpu_count(),
                 "memory": next((line for line in Path("/proc/meminfo").read_text().splitlines()
                                 if line.startswith("MemTotal:")), None)},
        "knobs": [{"name": name, "values": values, "note": KNOB_NOTES[name]}
                  for name, values in benchmark.space.items()],
        "constraints": ["Only the listed values are legal; shared_buffers is already capped at 40% of RAM.",
                        "Keep fsync, synchronous_commit, full_page_writes, and autovacuum enabled.",
                        "commit_siblings has no effect when commit_delay is zero."],
        "prior_trials": [json.loads(line) for line in Path(args.history).read_text().splitlines()
                         if line.strip()] if args.history else [],
        "profile": Path(args.profile).read_text() if args.profile else None,
    }


def response_schema(space):
    names = list(space)
    return {"type": "object", "additionalProperties": False,
            "properties": {
                "fixed": {"type": "array", "items": {"type": "object", "additionalProperties": False,
                          "properties": {"knob": {"type": "string", "enum": names},
                                         "value": {"type": "string"}, "reason": {"type": "string"}},
                          "required": ["knob", "value", "reason"]}},
                "narrowed": {"type": "array", "items": {"type": "object", "additionalProperties": False,
                             "properties": {"knob": {"type": "string", "enum": names},
                                            "values": {"type": "array", "items": {"type": "string"}},
                                            "reason": {"type": "string"}},
                             "required": ["knob", "values", "reason"]}}},
            "required": ["fixed", "narrowed"]}


def validate_advice(answer, space):
    """Return fixed values and searchable subsets, or reject the whole answer."""
    if not isinstance(answer, dict) or set(answer) != {"fixed", "narrowed"}:
        raise ValueError("Response needs fixed and narrowed lists")
    if not all(isinstance(answer[key], list) for key in answer):
        raise ValueError("fixed and narrowed must be lists")
    fixed, narrowed, seen = {}, {}, set()
    for item in answer["fixed"] + answer["narrowed"]:
        if not isinstance(item, dict) or not isinstance(item.get("reason"), str):
            raise ValueError("Each decision needs a reason")
        name = item.get("knob")
        if name not in space or name in seen:
            raise ValueError(f"Unknown or repeated knob: {name}")
        seen.add(name)
    for item in answer["fixed"]:
        name, value = item["knob"], item.get("value")
        if not isinstance(value, str) or value not in space[name]:
            raise ValueError(f"Invalid fixed value for {name}: {value}")
        fixed[name] = value
    for item in answer["narrowed"]:
        name, values = item["knob"], item.get("values")
        if (not isinstance(values, list) or not values or
                any(not isinstance(value, str) or value not in space[name] for value in values) or
                len(set(values)) != len(values)):
            raise ValueError(f"Invalid subset for {name}: {values}")
        narrowed[name] = [value for value in space[name] if value in values]
    reduced = {name: narrowed.get(name, values[:]) for name, values in space.items()
               if name not in fixed}
    if not reduced:
        raise ValueError("At least one knob must remain searchable")
    return fixed, reduced


def call_codex(ctx, space, output, args):
    schema = response_schema(space)
    prompt = ("Help autotune PostgreSQL 14 for the supplied pgbench workload. "
              "Select only settings that are highly likely to perform poorly to eliminate. "
              "Put a knob in fixed only when one value is justified; put it in narrowed "
              "when a subset should remain searchable. Leave uncertain knobs out of both lists. "
              "Use only supplied values. Give a short reason for every decision. "
              "Do not run commands or change the database.\n\n" + json.dumps(ctx, indent=2))
    (output / "request.json").write_text(json.dumps({"prompt": prompt, "schema": schema}, indent=2) + "\n")
    with tempfile.TemporaryDirectory(prefix="pg-llm-restrict-") as workdir:
        schema_path = Path(workdir) / "schema.json"
        response_path = Path(workdir) / "response.json"
        schema_path.write_text(json.dumps(schema))
        command = [args.codex_command, "exec", "--skip-git-repo-check", "--sandbox", "read-only",
                   "--output-schema", str(schema_path), "--output-last-message", str(response_path)]
        if args.codex_model:
            command.extend(["--model", args.codex_model])
        if args.codex_reasoning:
            command.extend(["--config", f"model_reasoning_effort={args.codex_reasoning}"])
        command.append("-")
        started = time.monotonic()
        process = subprocess.run(command, input=prompt, text=True, capture_output=True,
                                 cwd=workdir, timeout=args.advisor_timeout)
        elapsed = time.monotonic() - started
        (output / "advisor.log").write_text(
            f"exit_code={process.returncode}\n" + process.stdout + "\n" + process.stderr)
        if process.returncode:
            raise RuntimeError(f"Codex exited {process.returncode}; see advisor.log")
        raw = response_path.read_text()
    (output / "response.json").write_text(raw)
    return json.loads(raw), elapsed


class RestrictedTuner(MeasurementInterface):
    def __init__(self, args, benchmark, fixed, reduced):
        super().__init__(args=args, project_name="postgres", program_name="pgbench", program_version="14")
        self.benchmark, self.fixed, self.reduced = benchmark, fixed, reduced
        self.evaluations, self.requests, self.cache = 0, 0, {}

    def manipulator(self):
        manipulator = ConfigurationManipulator()
        for name, choices in self.reduced.items():
            manipulator.add_parameter(EnumParameter(name, choices))
        return manipulator

    def run(self, desired_result, input, limit):
        config = {**self.fixed, **desired_result.configuration.data}
        key = tuple(config[name] for name in self.benchmark.space)
        self.requests += 1
        if key not in self.cache:
            self.evaluations += 1
            self.cache[key] = self.benchmark.evaluate(config, f"trial-{self.evaluations:04d}")
        else:
            print("Reusing this configuration's search measurement.", flush=True)
        self.benchmark.save(self.benchmark.output / "search-counts.json", {
            "adapter_requests": self.requests, "unique_evaluations": self.evaluations,
            "cached_requests": self.requests - self.evaluations})
        return Result(time=1.0 / self.cache[key]["median_tps"])

    def save_final_config(self, configuration):
        self.benchmark.save(self.benchmark.output / "best-config.json",
                            {**self.fixed, **configuration.data})


def main():
    parser = opentuner.default_argparser()
    parser.add_argument("--fast", action="store_true")
    for name in ("duration", "warmup", "repeats", "scale"):
        parser.add_argument(f"--{name}", type=positive)
    parser.add_argument("--search-space", choices=SEARCH_SPACES, default="challenging")
    parser.add_argument("--search-seed", type=int, default=1)
    parser.add_argument("--output", type=Path)
    parser.add_argument("--history", type=Path, help="Optional JSONL of earlier trials for the advisor")
    parser.add_argument("--profile", type=Path, help="Optional text performance profile")
    parser.add_argument("--context-only", action="store_true", help="Print LLM context; do not call LLM or PostgreSQL")
    parser.add_argument("--space-only", action="store_true", help="Write space.json; do not run PostgreSQL")
    parser.add_argument("--advice-file", type=Path, help="Use a saved response JSON instead of calling Codex")
    parser.add_argument("--codex-command", default="codex")
    parser.add_argument("--codex-model")
    parser.add_argument("--codex-reasoning", choices=("low", "medium", "high", "xhigh", "max"))
    parser.add_argument("--advisor-timeout", type=positive, default=180)
    parser.set_defaults(parallelism=1, test_limit=12)
    args = parser.parse_args()
    defaults = (30, 5, 1, 10) if args.fast else (600, 120, 3, 100)
    for name, default in zip(("duration", "warmup", "repeats", "scale"), defaults):
        if getattr(args, name) is None:
            setattr(args, name, default)
    if args.parallelism != 1 or args.parallel_compile or args.pipelining:
        parser.error("Only serial, non-pipelined evaluation is supported")
    if args.test_limit is None or args.test_limit <= 0:
        parser.error("--test-limit must be positive")
    random.seed(args.search_seed)
    np.random.seed(args.search_seed)
    output = (args.output or Path(time.strftime("llm-restrict-results-%Y%m%d-%H%M%S"))).resolve()
    if output.exists() and not args.context_only:
        parser.error(f"Output already exists: {output}")
    benchmark = PostgresBenchmark(output, args.duration, args.warmup, args.repeats,
                                  args.scale, reuse_dataset=False, search_space=args.search_space)
    ctx = context(benchmark, args)
    if args.context_only:
        print(json.dumps(ctx, indent=2))
        return
    # benchmark.session() creates the result directory with exist_ok=False.
    # Stage the advice separately so it can be preserved when the session begins.
    with tempfile.TemporaryDirectory(prefix="pg-restrict-advice-") as staging_dir:
        staging = Path(staging_dir)
        try:
            if args.advice_file:
                raw = args.advice_file.read_text()
                (staging / "response.json").write_text(raw)
                answer, advisor_s = json.loads(raw), 0.0
            else:
                answer, advisor_s = call_codex(ctx, benchmark.space, staging, args)
            fixed, reduced = validate_advice(answer, benchmark.space)
        except (OSError, ValueError, KeyError, RuntimeError, subprocess.TimeoutExpired) as error:
            output.mkdir(parents=True)
            for source in staging.iterdir():
                shutil.copy2(source, output / source.name)
            raise SystemExit(f"LLM restriction failed: {error}; see {output}") from error
        benchmark.save(staging / "space.json", {"fixed": fixed, "ranges": reduced,
                                                 "original": benchmark.space, "advice": answer,
                                                 "advisor_seconds": advisor_s})
        if args.space_only:
            output.mkdir(parents=True)
            for source in staging.iterdir():
                shutil.copy2(source, output / source.name)
            print(f"Restricted space: {output / 'space.json'}")
            return
        signal.signal(signal.SIGTERM, interrupted)
        args.database = "sqlite:///" + str(output / "search.db")
        with benchmark.session():
            for source in staging.iterdir():
                shutil.copy2(source, output / source.name)
            benchmark.save(output / "search-space.json", reduced)
            benchmark.save(output / "arguments.json", {
                k: str(v) if isinstance(v, Path) else v for k, v in vars(args).items()})
            started = time.monotonic()
            tuner = RestrictedTuner(args, benchmark, fixed, reduced)
            TuningRunMain(tuner, args).main()
            benchmark.save(output / "search-summary.json", {
                "elapsed_seconds": time.monotonic() - started,
                "advisor_seconds": advisor_s, "unique_evaluations": tuner.evaluations,
                "request_budget": args.test_limit})
    print(f"Results: {output}")


if __name__ == "__main__":
    main()
