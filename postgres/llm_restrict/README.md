# LLM restrict for PostgreSQL

This runs one Codex advice call **before** OpenTuner. Codex sees the fixed
PostgreSQL 14 pgbench workload, the chosen discrete search space after the
usable RAM cap, host CPU and memory, optional earlier trials, and an optional
profile. It returns knobs to fix and smaller allowed-value sets. The response
is checked against the original legal values before any database work starts.
Knobs it leaves out retain their full set of values.

The tuner searches only the remaining knobs. Each trial still goes through
`../opentuner/postgres_benchmark.py`, which applies the full configuration,
checks effective settings, rebuilds the pgbench dataset, measures TPS, and
restores the original PostgreSQL settings when the session ends. Fixed knobs
are included in every trial and in `best-config.json`.

On the experiment host, from `postgres/llm_restrict`, after `uv sync` in `postgres`:

```bash
uv run tune_postgres.py --fast --search-space=challenging --test-limit=48
```

The defaults match the existing tuner except that this command chooses the
`challenging` space. `--fast` means a scale-10 dataset, 5-second warm-up,
30-second measurement, and one repetition. The default test limit is 12.
Run as the owner of the project PostgreSQL instance, without sudo. Sign in to
the local `codex` CLI first, or pass `--codex-command`, `--codex-model`,
`--codex-reasoning`, and `--advisor-timeout` as needed. The default advisor is
`gpt-6-luna` at medium reasoning effort.

Review the advisor's input without calling Codex or touching PostgreSQL:

```bash
uv run tune_postgres.py --fast --context-only
```

To inspect or run the underlying Codex request yourself, first write the
prompt and JSON schema without calling Codex or PostgreSQL:

```bash
uv run tune_postgres.py --fast --search-space=challenging --test-limit=48 \
  --request-only
codex exec --skip-git-repo-check --sandbox read-only \
  --output-schema "$PWD/schema.json" --output-last-message "$PWD/response.json" \
  --model gpt-6-luna --config model_reasoning_effort=medium - < prompt.txt
cat response.json
```

Run these commands from `postgres/llm_restrict`. `--request-only` writes
`prompt.txt`, `schema.json`, and `request.json` in the current directory; it
replaces those three files if they already exist. `restrict_prompt.txt` is the default
prompt; `--prompt-file=PATH` lets you try another version. The response now
includes a top-level `rationale`, so an empty restriction should have an
explanation. The script still accepts older saved responses without that field.

Generate and inspect a restriction without touching PostgreSQL:

```bash
uv run tune_postgres.py --fast --space-only --output=review-space
cat review-space/space.json
```

Use `--advice-file=PATH` to replay a saved `response.json` without another LLM
call. The expected object has `fixed` and `narrowed` lists. For example:

```json
{
  "fixed": [{"knob": "wal_compression", "value": "on", "reason": "Hypothesis to test"}],
  "narrowed": [{"knob": "shared_buffers", "values": ["1GB", "2GB", "4GB"], "reason": "Hypothesis to test"}]
}
```

The run writes `request.json`, `prompt.txt`, `schema.json`, `response.json`,
`advisor.log`, and `space.json`,
alongside the normal OpenTuner result files. `space.json` records the original
space, fixed values, reduced space, reasons, and advisor time. OpenTuner's
`--stop-after` clock starts after the advice call; `search-summary.json` records
advisor time separately. Set an equal total time or evaluation budget when
comparing this with an unguided run. A narrowed space expresses an LLM
hypothesis, not evidence that excluded values are slow. Independently validate
the selected configuration before claiming a speedup.
