# LLM-only PostgreSQL search

This adapts the per-turn prompt, structured full-configuration answer, history,
and call logging from `ai_workloads/run_llm_search.py` to the PostgreSQL
benchmark. Codex chooses **every** configuration. This version does not use
OpenTuner's bandit or its other search techniques. The benchmark and its
lock, safety checks, dataset rebuild, measurement, and settings restoration
come from `../opentuner/postgres_benchmark.py`.

On the experiment host, from `postgres/llm_search`, run as the PostgreSQL instance owner:

```bash
uv run tune_postgres.py --fast --search-space=challenging --test-limit=24
```

`--fast` uses the same scale-10, 5-second warm-up, one 30-second repetition,
16 clients, and 4 pgbench threads as the OpenTuner comparison. The model
defaults to `gpt-6-luna` at medium reasoning. Override with `--codex-model`,
`--codex-reasoning`, `--codex-command`, `--advisor-timeout`, or `--prompt`.
`--context-only` prints the first-call context without contacting Codex or
PostgreSQL.

The first call sees the complete legal space, host and workload details, and
the instance's current searched settings. Later calls also see every completed
trial, the best so far, measured PostgreSQL counter changes, and any rejected
proposal for the current trial. Codex returns one full configuration and a
reason. The script rejects missing, out-of-space, or repeated configurations
and asks Codex again (up to `--max-proposal-attempts`, default 3). It never
replaces an invalid answer with a random OpenTuner candidate. The
`--test-limit` budget counts distinct benchmark evaluations; failed or
repeated LLM proposals consume calls and time but no benchmark slot.

Hardware details are captured once, saved in `hardware.json`, and included in
every Codex request. They include selected `lscpu` fields (CPU model, core and
thread topology, caches, and NUMA information), total and available memory,
usable CPU and RAM limits, `lsblk` device size and rotational status, and the database filesystem from
`df`. Missing utilities leave those fields empty instead of stopping a run.

The run directory contains:

- `llm_calls/0001/`, etc.: exact prompt, schema, command, raw response, and CLI log.
- `llm_calls.jsonl`: all accepted and rejected proposals, reasons, and call time.
- `trial-0001/`, etc.: the existing benchmark's configuration, effective
  settings, repetition measurements, counters, and result or failure.
- `trials.jsonl`: compact trial history sent to later calls.
- `best-config.json`, `search-space.json`, `arguments.json`, and
  `hardware.json` and `search-summary.json`.

`search-summary.json` includes the elapsed LLM plus benchmark search time.
The PostgreSQL instance is restored by the benchmark session on exit or
failure; recovery instructions are written in the run directory. A benchmark
failure stops the run so database issues are not silently treated as poor
scores. Each candidate uses one measured repetition in `--fast` mode, so
independently repeat and alternate leading configurations before claiming a
speedup. The existing `../plot_experiment_comparison.py` can compare this
run's trial TPS with another experiment.
