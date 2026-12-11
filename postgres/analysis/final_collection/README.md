# PostgreSQL final collection figures

These figures adapt the score, best-so-far, time-to-best, and useful/wasted
evaluation views in the AI workload report screenshot to the PostgreSQL 14
pgbench experiments. They use the seven completed 50-evaluation runs in
`../../hidden/` plus the five default-configuration measurements in
`../../hidden/baseline/`.

Rebuild from this directory:

```bash
MPLCONFIGDIR=/tmp/llmtune-mpl python3 plot_results.py
```

Outputs are `trajectories.png`/`.pdf`, `time_to_best.png`/`.pdf`,
`evaluations.png`/`.pdf`, and `metrics.csv`.

The separate independent comparison of the default, 10% restriction winner,
and pure OpenTuner winner is documented in `validation_report.md`. Its exact
settings are in `validation-configs.json`, the selected recommendation in
`recommended-config.json`, and the full measurements in
`../../hidden/validation-results-20261207-201714/`.

## Definitions

- Baseline is the mean of the five default PostgreSQL measurements:
  **7,377.002336 TPS**. Score is a trial's measured TPS divided by this mean.
- The trajectory chart uses raw TPS on a zoomed 7,200+ TPS axis to show the
  best-so-far jumps. Downward triangles along the bottom mark measured trials
  below 7,200 TPS; their full values remain in the run logs.
- Tuning time is cumulative time through each completed evaluation, including
  LLM calls. The OpenTuner, phased-restrict, and LLM-search runners use their
  own cumulative time fields. The baseline measurements are separate and are
  not counted in tuning time.
- Time to best is the first trial with the highest measured TPS in that run.
  There is only one run per method, so this is not a median over repeated runs.
- Wasted evaluations follow the screenshot's definition: TPS below half of
  baseline (3,688.5 TPS), or a failed pgbench evaluation. Rejected LLM proposals
  and OpenTuner cache hits do not consume a database evaluation and are not
  included in these bars. Only the 35% restriction run has a wasted evaluation
  under this definition (one of 50).
- All runs began with the same PostgreSQL settings and used the challenging
  space, scale 10, 5-second warm-up, one 30-second measurement, 16 clients,
  and four pgbench threads. Each has 50 measured configurations. LLM search
  took longer in wall time because it made 71 Codex calls, including 21
  recovery calls.

The search measurements are single samples of each configuration, not
independent validation. Differences in best TPS should not be described as
confirmed speedups without repeated alternating measurements of the selected
configurations. The useful/wasted metric is faithful to the AI workload chart,
but separates these PostgreSQL methods poorly because nearly all trials are
above half of baseline.

There is a larger repeatability concern: trial 6 in the 35% and 50%
restriction runs used the same candidate and had identical effective
PostgreSQL settings, but measured **4,908.6 versus 7,388.4 TPS**. Neither
measurement recorded a checkpoint. The saved artifacts do not establish
whether this came from host contention, storage state, or another source.
The zoomed plot marks low trials at its floor; use the trial logs for their
actual TPS. Alternating independent retests of the baseline and selected
configurations are needed before interpreting small peak differences.
