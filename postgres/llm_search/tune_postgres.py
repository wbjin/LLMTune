"""LLM-only PostgreSQL search: Codex chooses every configuration to benchmark."""

import argparse
import json
import math
import os
from pathlib import Path
import platform
import signal
import statistics
import subprocess
import sys
import tempfile
import time

# Reuse the existing database lock, benchmark protocol, and restoration logic.
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "opentuner"))
from postgres_benchmark import PG_DATA, PostgresBenchmark, SEARCH_SPACES, positive  # noqa: E402
from host_config import usable_cpu_count, usable_memory_bytes  # noqa: E402

PROMPT = Path(__file__).with_name("search_prompt.txt")
KNOB_NOTES = {
    "shared_buffers": "PostgreSQL buffer cache; uses RAM.",
    "max_wal_size": "WAL size allowed before checkpoint pressure; uses disk.",
    "wal_compression": "Compress full-page WAL images; trades CPU for less I/O.",
    "commit_delay": "Microseconds to wait for a possible group commit.",
    "commit_siblings": "Active transactions needed before commit_delay applies.",
    "min_wal_size": "Minimum WAL retained for reuse.",
    "wal_buffers": "Shared memory used to buffer WAL writes.",
    "checkpoint_timeout": "Maximum time between automatic checkpoints.",
    "checkpoint_completion_target": "Fraction of the interval used to spread checkpoint writes.",
    "bgwriter_delay": "Delay between background writer rounds.",
    "bgwriter_lru_maxpages": "Maximum buffers written per background writer round.",
    "bgwriter_lru_multiplier": "Multiplier for estimated background writer demand.",
    "wal_writer_delay": "Delay between WAL writer flushes.",
}
COUNTERS = {
    "bgwriter": ("checkpoints_timed", "checkpoints_req", "buffers_checkpoint",
                 "buffers_clean", "buffers_backend"),
    "wal": ("wal_records", "wal_fpi", "wal_bytes"),
}
CPU_FIELDS = {
    "Architecture", "Vendor ID", "Model name", "Model", "CPU(s)",
    "On-line CPU(s) list", "Socket(s)", "Core(s) per socket",
    "Thread(s) per core", "NUMA node(s)", "L1d cache", "L1i cache",
    "L2 cache", "L3 cache", "CPU MHz", "CPU max MHz",
}


def save(path, value):
    path.write_text(json.dumps(value, indent=2, default=str) + "\n")


def append_jsonl(path, value):
    with path.open("a") as handle:
        handle.write(json.dumps(value, default=str) + "\n")


def interrupted(signum, frame):
    raise KeyboardInterrupt(f"Received signal {signum}")


def command_output(argv):
    """Read a hardware fact without making a missing utility stop tuning."""
    try:
        result = subprocess.run(argv, capture_output=True, text=True, timeout=5)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return result.stdout.strip() if result.returncode == 0 else None


def hardware_snapshot():
    """Capture compact CPU, memory, and storage details once per run."""
    cpu_text = command_output(["lscpu"]) or ""
    cpu = {}
    for line in cpu_text.splitlines():
        key, sep, value = line.partition(":")
        if sep and (key.strip() in CPU_FIELDS or key.strip().startswith("NUMA node")):
            cpu[key.strip()] = value.strip()

    memory = {}
    meminfo = Path("/proc/meminfo")
    if meminfo.exists():
        for line in meminfo.read_text().splitlines():
            key, sep, value = line.partition(":")
            if sep and key in ("MemTotal", "MemAvailable", "SwapTotal"):
                memory[key] = value.strip()

    devices = []
    raw_devices = command_output(["lsblk", "-J", "-b", "-o",
                                  "NAME,TYPE,SIZE,ROTA,MODEL,MOUNTPOINTS"])
    if raw_devices:
        try:
            def collect(items):
                for item in items:
                    if item.get("type") in ("disk", "part", "lvm", "crypt"):
                        devices.append({key: item.get(key) for key in
                                        ("name", "type", "size", "rota", "model", "mountpoints")})
                    collect(item.get("children") or [])
            collect(json.loads(raw_devices).get("blockdevices", []))
        except (ValueError, TypeError, AttributeError):
            devices = []

    return {
        "architecture": platform.machine(),
        "kernel": platform.release(),
        "logical_cpu_count": os.cpu_count(),
        "usable_cpu_count": usable_cpu_count(),
        "usable_memory_bytes": usable_memory_bytes(),
        "lscpu": cpu,
        "memory": memory,
        "block_devices": devices[:24],
        "database_filesystem": command_output(["df", "-hT", str(PG_DATA)]),
    }


def counter_deltas(measurements):
    """Compact evidence from the measured phase, summed across repetitions."""
    totals = {}
    for measurement in measurements:
        for group, names in COUNTERS.items():
            before = (measurement.get("before") or {}).get(group) or {}
            after = (measurement.get("after") or {}).get(group) or {}
            for name in names:
                try:
                    delta = float(after[name]) - float(before[name])
                except (KeyError, TypeError, ValueError):
                    continue
                if math.isfinite(delta):
                    totals[f"{group}.{name}"] = totals.get(f"{group}.{name}", 0) + delta
    return totals


def context(benchmark, args, initial_settings=None, trials=None, rejected=None, hardware=None):
    trials = list(trials or [])
    rejected = list(rejected or [])
    best = max((trial for trial in trials if "median_tps" in trial),
               key=lambda trial: trial["median_tps"], default=None)
    return {
        "objective": "Maximize median pgbench transactions per second (TPS).",
        "workload": {"postgresql_version": "14", "pgbench": "TPC-B-like read/write",
                     "query_mode": "simple", "clients": 16, "threads": 4,
                     "scale": args.scale, "duration_s": args.duration,
                     "warmup_s": args.warmup, "repetitions": args.repeats,
                     "dataset_rebuilt_each_repetition": True},
        "host": hardware if hardware is not None else hardware_snapshot(),
        "knobs": [{"name": name, "values": choices, "current_value":
                   (initial_settings or {}).get(name), "note": KNOB_NOTES[name]}
                  for name, choices in benchmark.space.items()],
        "constraints": ["Use only the listed values. All thirteen knobs need values.",
                        "Keep fsync, synchronous_commit, full_page_writes, and autovacuum on.",
                        "commit_siblings has no effect when commit_delay is zero."],
        "best_so_far": ({"trial": best["trial"], "config": best["config"],
                         "median_tps": best["median_tps"]} if best else None),
        "tried_so_far": trials,
        "rejected_proposals": rejected,
        "remaining_evaluations": args.test_limit - len(trials),
    }


def response_schema(space):
    return {"type": "object", "additionalProperties": False,
            "properties": {
                "config": {"type": "object", "additionalProperties": False,
                           "properties": {name: {"type": "string", "enum": choices}
                                          for name, choices in space.items()},
                           "required": list(space)},
                "reason": {"type": "string"}},
            "required": ["config", "reason"]}


def validate_answer(answer, space, seen):
    if not isinstance(answer, dict) or set(answer) != {"config", "reason"}:
        raise ValueError("Answer needs config and reason")
    if not isinstance(answer["reason"], str) or not answer["reason"].strip():
        raise ValueError("Reason must be nonempty text")
    config = answer["config"]
    if not isinstance(config, dict) or set(config) != set(space):
        raise ValueError("Config must specify every searchable knob exactly once")
    for name, choices in space.items():
        if not isinstance(config[name], str) or config[name] not in choices:
            raise ValueError(f"{name}={config[name]!r} is outside the legal space")
    key = tuple(config[name] for name in space)
    if key in seen:
        raise ValueError("Configuration was already benchmarked")
    return config, key


def ask_codex(ctx, schema, call_dir, args):
    """One isolated structured-output call. Never substitutes a random config."""
    call_dir.mkdir()
    prompt = args.prompt.read_text().strip() + "\n\n" + json.dumps(ctx, indent=2, default=str)
    (call_dir / "prompt.txt").write_text(prompt + "\n")
    save(call_dir / "schema.json", schema)
    with tempfile.TemporaryDirectory(prefix="pg-llm-search-") as workdir:
        schema_path = Path(workdir) / "schema.json"
        response_path = Path(workdir) / "response.json"
        save(schema_path, schema)
        command = [args.codex_command, "exec", "--skip-git-repo-check", "--sandbox", "read-only",
                   "--output-schema", str(schema_path), "--output-last-message", str(response_path),
                   "--model", args.codex_model, "--config",
                   f"model_reasoning_effort={args.codex_reasoning}", "-"]
        save(call_dir / "request.json", {"argv": command, "stdin": prompt})
        started = time.monotonic()
        try:
            process = subprocess.run(command, input=prompt, capture_output=True, text=True,
                                     cwd=workdir, timeout=args.advisor_timeout)
        except (OSError, subprocess.TimeoutExpired) as error:
            (call_dir / "advisor.log").write_text(repr(error) + "\n")
            raise RuntimeError(f"Codex call failed; see {call_dir / 'advisor.log'}") from error
        elapsed = time.monotonic() - started
        (call_dir / "advisor.log").write_text(
            f"exit_code={process.returncode}\n" + process.stdout + "\n" + process.stderr)
        if process.returncode:
            raise RuntimeError(f"Codex exited {process.returncode}; see {call_dir / 'advisor.log'}")
        if not response_path.is_file():
            raise RuntimeError(f"Codex wrote no response; see {call_dir / 'advisor.log'}")
        raw = response_path.read_text()
    (call_dir / "response.json").write_text(raw)
    try:
        return json.loads(raw), elapsed
    except json.JSONDecodeError as error:
        raise RuntimeError(f"Codex response is not JSON; see {call_dir / 'response.json'}") from error


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fast", action="store_true")
    for name in ("duration", "warmup", "repeats", "scale"):
        parser.add_argument(f"--{name}", type=positive)
    parser.add_argument("--search-space", choices=SEARCH_SPACES, default="challenging")
    parser.add_argument("--test-limit", type=positive, default=12,
                        help="Number of distinct benchmark configurations (default: 12)")
    parser.add_argument("--output", type=Path)
    parser.add_argument("--prompt", type=Path, default=PROMPT)
    parser.add_argument("--codex-command", default="codex")
    parser.add_argument("--codex-model", default="gpt-6-luna")
    parser.add_argument("--codex-reasoning", choices=("low", "medium", "high", "xhigh", "max"),
                        default="medium")
    parser.add_argument("--advisor-timeout", type=positive, default=180)
    parser.add_argument("--max-proposal-attempts", type=positive, default=3,
                        help="Maximum Codex calls to get one new valid config")
    parser.add_argument("--context-only", action="store_true",
                        help="Print the first-call context without calling Codex or PostgreSQL")
    args = parser.parse_args()
    defaults = (30, 5, 1, 10) if args.fast else (600, 120, 3, 100)
    for name, default in zip(("duration", "warmup", "repeats", "scale"), defaults):
        if getattr(args, name) is None:
            setattr(args, name, default)
    output = (args.output or Path(time.strftime("llm-search-results-%Y%m%d-%H%M%S"))).resolve()
    benchmark = PostgresBenchmark(output, args.duration, args.warmup, args.repeats,
                                  args.scale, reuse_dataset=False, search_space=args.search_space)
    if args.context_only:
        print(json.dumps(context(benchmark, args, hardware=hardware_snapshot()), indent=2))
        return
    if output.exists():
        parser.error(f"Output already exists: {output}")
    if not args.prompt.is_file():
        parser.error(f"Prompt file does not exist: {args.prompt}")
    previous_sigterm = signal.getsignal(signal.SIGTERM)
    signal.signal(signal.SIGTERM, interrupted)
    trials, seen, call_count = [], set(), 0
    try:
        with benchmark.session():
            save(output / "arguments.json", {name: str(value) if isinstance(value, Path) else value
                                             for name, value in vars(args).items()})
            save(output / "search-space.json", benchmark.space)
            initial = json.loads((output / "initial-settings.json").read_text())
            hardware = hardware_snapshot()
            save(output / "hardware.json", hardware)
            schema = response_schema(benchmark.space)
            calls_dir = output / "llm_calls"
            calls_dir.mkdir()
            started = time.monotonic()
            status = "incomplete"
            try:
                while len(trials) < args.test_limit:
                    rejected = []
                    for attempt in range(1, args.max_proposal_attempts + 1):
                        call_count += 1
                        call_dir = calls_dir / f"{call_count:04d}"
                        ctx = context(benchmark, args, initial, trials, rejected, hardware)
                        answer, llm_s = ask_codex(ctx, schema, call_dir, args)
                        error = None
                        try:
                            config, key = validate_answer(answer, benchmark.space, seen)
                        except ValueError as invalid:
                            error = str(invalid)
                            rejected.append({"config": answer.get("config") if isinstance(answer, dict) else None,
                                             "error": error})
                        append_jsonl(output / "llm_calls.jsonl", {
                            "call": call_count, "for_trial": len(trials) + 1, "attempt": attempt,
                            "wall_s": round(llm_s, 2), "model": args.codex_model,
                            "reasoning": args.codex_reasoning,
                            "config": answer.get("config") if isinstance(answer, dict) else None,
                            "reason": answer.get("reason") if isinstance(answer, dict) else None,
                            "accepted": error is None, "error": error})
                        if error is None:
                            break
                        print(f"[llm-search] call {call_count}: {error}; retry {attempt}/{args.max_proposal_attempts}",
                              flush=True)
                    else:
                        raise RuntimeError(f"Codex did not provide a new legal configuration for trial "
                                           f"{len(trials) + 1}; see {output / 'llm_calls.jsonl'}")
                    trial_num = len(trials) + 1
                    seen.add(key)
                    result = benchmark.evaluate(config, f"trial-{trial_num:04d}")
                    measurement = result["measurements"]
                    rec = {"trial": trial_num, "llm_call": call_count, "config": config,
                           "median_tps": result["median_tps"],
                           "median_latency_ms": statistics.median(m["latency_ms"] for m in measurement),
                           "elapsed_seconds": result["elapsed_seconds"],
                           "counter_deltas": counter_deltas(measurement)}
                    trials.append(rec)
                    append_jsonl(output / "trials.jsonl", rec)
                    best = max(trials, key=lambda trial: trial["median_tps"])
                    save(output / "best-config.json", best["config"])
                    print(f"[llm-search] trial {trial_num}/{args.test_limit}: "
                          f"{rec['median_tps']:.2f} TPS; best {best['median_tps']:.2f} "
                          f"(trial {best['trial']})", flush=True)
                status = "complete"
            finally:
                save(output / "search-summary.json", {
                    "status": status, "elapsed_seconds": time.monotonic() - started,
                    "llm_calls": call_count, "unique_evaluations": len(trials),
                    "request_budget": args.test_limit,
                    "best_tps": max((trial["median_tps"] for trial in trials), default=None)})
    finally:
        signal.signal(signal.SIGTERM, previous_sigterm)
    print(f"Results: {output}")


if __name__ == "__main__":
    main()
