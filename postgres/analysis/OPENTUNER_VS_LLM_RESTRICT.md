# Plain OpenTuner vs. LLM restrict on PostgreSQL

## Experiment

I compared the runs in [`llm-restrict-results-20261202-093506`](../hidden/llm-restrict-results-20261202-093506/search-summary.json) and [`opentuner-results-20261202-110041`](../hidden/opentuner-results-20261202-110041/search-summary.json). Both used the `challenging` PostgreSQL 14 search space, pgbench scale 10, a 5-second warm-up, one 30-second measurement per candidate, seed 1, and a 48-request limit. Both completed 48 unique evaluations with no failed trials. The initial PostgreSQL settings recorded in the two runs match.

The `llm_restrict` run made one Codex call before OpenTuner. Its [advice](../hidden/llm-restrict-results-20261202-093506/space.json) had empty `fixed` and `narrowed` lists. Consequently, both runs searched the same **11,197,440** possible configurations. This experiment compares two OpenTuner trajectories on the same space; it does not test whether narrowing a space helps.

## Results

| Measure | LLM restrict run | Plain OpenTuner run |
|---|---:|---:|
| Highest observed TPS | **426.93** at trial 20 | **424.09** at trial 36 |
| Median TPS over 48 trials | 415.77 | 417.25 |
| Unique evaluations / failures | 48 / 0 | 48 / 0 |
| OpenTuner search time | 2,285.84 s (38m 06s) | 2,299.23 s (38m 19s) |
| Codex advice time | 8.25 s | none |

The LLM-labeled run's highest observed score was 2.84 TPS (0.67%) above the plain run's highest score. Plain OpenTuner had the higher median across its 48 trial measurements. That median describes the candidates sampled in each run; it is not an independent measurement of either final configuration. By trial 12, plain OpenTuner had seen 423.03 TPS, versus 421.98 TPS in the LLM-labeled run. The latter first reached 426.93 TPS at trial 20 and did not exceed it in the remaining 28 trials.

![Measured TPS for each trial and cumulative best TPS](../opentuner_vs_llm_restrict.png)

Dots are individual trial measurements. Solid step lines track the best TPS seen up to each trial; stars mark each run's final highest observation. The plot zooms in on the observed TPS range to make the differences visible.

Recreate the chart from `postgres/` with:

```bash
uv run --with matplotlib plot_experiment_comparison.py \
  hidden/llm-restrict-results-20261202-093506 \
  hidden/opentuner-results-20261202-110041 \
  --label-a 'LLM restrict' --label-b 'Plain OpenTuner' \
  --title 'PostgreSQL tuning: measured TPS and best found' \
  --output opentuner_vs_llm_restrict.png
```

## Selected configurations

The selected configurations differ. The full JSON files are [LLM restrict best](../hidden/llm-restrict-results-20261202-093506/best-config.json) and [plain OpenTuner best](../hidden/opentuner-results-20261202-110041/best-config.json).

| PostgreSQL setting | LLM restrict best | Plain OpenTuner best |
|---|---|---|
| `bgwriter_delay` | `100ms` | `10ms` |
| `bgwriter_lru_maxpages` | `100` | `500` |
| `bgwriter_lru_multiplier` | `2` | `4` |
| `checkpoint_completion_target` | `0.5` | `0.5` |
| `checkpoint_timeout` | `15min` | `15min` |
| `commit_delay` | `10` | `50` |
| `commit_siblings` | `5` | `1` |
| `max_wal_size` | `8GB` | `2GB` |
| `min_wal_size` | `80MB` | `80MB` |
| `shared_buffers` | `256MB` | `2GB` |
| `wal_buffers` | `16MB` | `4MB` |
| `wal_compression` | `off` | `on` |
| `wal_writer_delay` | `10ms` | `200ms` |

## Interpretation and limit

I found 27 configurations measured in both runs. For those matched configurations, the median absolute difference between the two TPS readings was **3.87 TPS**; the largest was **14.02 TPS**. The LLM-labeled winner measured [426.93 TPS in its run](../hidden/llm-restrict-results-20261202-093506/trial-0020/result.json) but [412.91 TPS in the plain run](../hidden/opentuner-results-20261202-110041/trial-0030/result.json). The plain winner measured [424.09 TPS in its run](../hidden/opentuner-results-20261202-110041/trial-0036/result.json) and [417.41 TPS in the LLM-labeled run](../hidden/llm-restrict-results-20261202-093506/trial-0022/result.json).

This run-to-run variation is larger than the 2.84 TPS gap between the two winners. Each candidate had one short measured repetition, and neither selected configuration has an independent validation result in these folders. I therefore cannot conclude that either approach or selected configuration is reliably faster. To compare the selected settings, I would run repeated, alternating measurements of the two complete configurations under the same workload. To test **LLM restrict itself**, I would also need a run where Codex actually removes some values from the search space.
