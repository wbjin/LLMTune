# Independent PostgreSQL configuration validation

I selected the best observed configuration from the 10% restriction run as a
candidate, then measured it against the saved default and pure OpenTuner's
search winner. The completed remote run is archived in
`../../hidden/validation-results-20261207-201714/`.

Each configuration received six fresh measurements. The test used all six
orders of the three configurations, once each, so every configuration appeared
twice in each position. Every measurement rebuilt the scale-10 dataset, warmed
up for five seconds, and ran the same 30-second, 16-client, four-thread pgbench
workload used during tuning. The run took 12.1 minutes and restored PostgreSQL's
original settings afterward.

| Configuration | Median TPS | Range TPS | Median vs fresh default |
| --- | ---: | ---: | ---: |
| Default | 7,381.8 | 7,210.4–7,482.3 | — |
| LLM restrict 10% winner | 7,455.6 | 7,387.5–7,556.4 | +1.00% |
| Pure OpenTuner winner | **7,556.4** | 7,372.4–7,613.9 | **+2.37%** |

Across the six rounds, the OpenTuner configuration beat the default in five,
and the LLM restrict configuration beat it in all six. OpenTuner beat the LLM
restrict configuration in four of six rounds. The mean within-round gains over
default were 150.6 TPS for OpenTuner and 85.7 TPS for LLM restrict. The
OpenTuner-versus-LLM difference is small relative to the observed variation.

**Recommendation for this specific box and pgbench workload:** use the exact
OpenTuner configuration in `recommended-config.json` if maximizing measured
TPS is the objective. It reserves 16 GB for `shared_buffers`; the scale-10
database is only about 173 MB, so this is not an economical general-purpose
recommendation. The LLM restrict candidate uses 1 GB of `shared_buffers` and
had a median only 1.3% below OpenTuner's in this validation. None of these
measurements identifies which individual knob caused the difference, and they
do not establish performance on a different workload or host.
