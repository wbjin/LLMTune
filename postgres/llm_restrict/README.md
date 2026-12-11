# LLM restrict for PostgreSQL

## Restrict partway through a fixed evaluation budget

`tune_phased.py` adds the mid-run restriction schedule used by `ai_workloads`.
The percentages refer to **distinct PostgreSQL configurations measured**, so
20% of a 50-evaluation budget means 10 completed pgbench evaluations before
the selected LLM is called. This keeps the database measurement budget comparable to the
plain OpenTuner run. Multiple points make multiple LLM calls:

```bash
# One call before tuning (the 0% case):
uv run --no-sync tune_phased.py --fast --search-space=challenging \
  --evaluation-limit=50 --restrict-at=0

# Search the full space for 10 evaluations, then call the LLM once:
uv run --no-sync tune_phased.py --fast --search-space=challenging \
  --evaluation-limit=50 --restrict-at=20

# Call the LLM after 10 and 25 evaluations:
uv run --no-sync tune_phased.py --fast --search-space=challenging \
  --evaluation-limit=50 --restrict-at=20,50
```

For a Claude CLI run with the same 50-evaluation budget, add `--llm=claude`:

```bash
cd ~/LLMTune/postgres/llm_restrict
uv run --no-sync tune_phased.py --fast --search-space=challenging \
  --evaluation-limit=50 --restrict-at=10 --llm=claude
```

The default Claude model is `claude-opus-5-5` at high effort, matching
`ai_workloads`. Change it with `--claude-model`, `--claude-effort`, or
`--claude-command`. Sign in to the CLI with `claude auth login` first.
Claude's exact request, structured response, raw CLI envelope, usage, and
estimated cost are saved under `advice-XX/`. The default remains Codex.

The run keeps one PostgreSQL lock, settings backup, and 50-evaluation budget.
Each OpenTuner phase gets a separate search database because its parameter
space changes after advice. Each LLM call sees the full original legal space
and all earlier trials in this run; later calls may revise earlier restrictions.
The next phase is seeded with the best earlier configuration that remains
legal. No configuration is benchmarked twice merely because a phase changed.

Outputs include `trials.jsonl` (trial number, phase, TPS, and cumulative tuning
time), `requests.jsonl`, `restriction-events.jsonl` (evaluation and elapsed-time
checkpoint), `advice-XX/` (exact request, response, and space), `phase-XX/`
(separate OpenTuner database and summary), `best-config.json`, and
`search-summary.json`. The latter records LLM calls and time separately from
database evaluations. `--advice-file` can be repeated once per checkpoint to
replay saved answers. The original `tune_postgres.py` remains the one-shot
pre-run implementation; its `--test-limit` counts OpenTuner requests. The
phased runner uses `--evaluation-limit` and rejects `--test-limit`.

The `--fast` protocol is the same scale-10, five-second warm-up, 30-second
measurement, 16-client, four-pgbench-thread protocol as the pure OpenTuner
run. Each candidate is measured once during search; validate selected
configurations independently before reporting a speedup.

The one-shot `tune_postgres.py` runs one LLM advice call **before** OpenTuner. The LLM sees the fixed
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
the local `codex` CLI first for the default backend, or pass `--codex-command`, `--codex-model`,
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
With `--llm=claude`, `--request-only` instead writes `system-prompt.txt`,
`context.json`, `schema.json`, and the exact CLI arguments in `request.json`.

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
