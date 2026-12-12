# Running the preliminary experiments (desktop WSL, CPU only)

All steps run in WSL, from `ai_workloads/`, on platform `wsl` (the default there).
Add `--dry-run` to any command to see the exact command without running anything.

## 0. Native Linux desktop (final runs, since 2026-12-02)

Setup once: `bash /home/carlknox/Nextcloud/School/CSE592/final_project/tools/setup_linux_desktop.sh;`
Platform `linux-desktop`; models in `~/models/`. Final queue (Llama 3.1 8B, 30-min runs until 15:45, then the analysis,
a pause until 16:45, then 1-hour runs; progress in `runs/final-llama-<start>.txt`):

```bash
cd /home/carlknox/Nextcloud/School/CSE592/final_project/LLMTune/ai_workloads; setsid nohup bash testplan/final_llama.sh > /dev/null 2>&1 &
```

Stop: `pkill -f testplan/final_llama.sh; pkill -f "python run_";`
Results (30-min runs): `runs/analysis-linux-desktop-Meta-Llama-3.1-8B-Instruct-Q4_K_M/RESULTS.md`; 1-hour runs: same name + `-60min`.

Standalone LLM agent (method 1), on its own: Claude in a sandbox folder that cannot see the project, tunes for --budget-s:

```bash
source ~/.venvs/cse592/bin/activate;
python run_llm_oneshot.py --platform linux-desktop --model /home/carlknox/models/Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf --timeout 300 --budget-s 1800;
```

## Setup (once per shell)

```bash
cd <path to LLMTune>/ai_workloads
source ~/.venvs/cse592/bin/activate
```

`deactivate` leaves the environment.

Before measuring: close other heavy apps, and keep the Windows power plan on
High performance for every run.

Run folders are named `runs/<timestamp>_llama-<model>_<platform>_<config>_<test>`, e.g.
`…_llama-Qwen3.5-0.8B-Q8_0_wsl_default_baseline`, `…_windows_best-throughput_perf-stat`; OpenTuner runs
`…_<platform>_opentune-base_<objective>`, with `-system` appended when run with `--allow-system`. `default` = llama.cpp with nothing changed;
`best-<objective>` = `best_config.json` of an OpenTuner run with that objective.

## 1. Baseline

About 4 min: 5 calls of ~30 s each plus cooldowns (estimate). Rerun it whenever `--delay`
or the workload changes: the OpenTuner scores are relative to it.

```bash
python run_baseline.py --trials 5 --cooldown 30
```

Output: `runs/<…_default_baseline>/` with `summary.json` and `REPORT.md`.

## 2. OpenTuner

Point `--baseline` at the summary from step 1. Two runs, 4 h each, one after the other
(never in parallel: they would compete for the CPU). Use tmux so they survive a closed terminal.

```bash
python run_opentune_base.py --objective throughput --baseline runs/<…_default_baseline>/summary.json --stop-after 14400 --timeout 300
python run_opentune_base.py --objective latency    --baseline runs/<…_default_baseline>/summary.json --stop-after 14400 --timeout 300
```

- `throughput` = `tg_tps / tg_tps0` (generation speed).
- `latency` = `ttft0 / ttft`, with TTFT = `n_prompt / pp_tps`: only prompt processing counts,
  so knobs that only affect generation do not change this score.

Budget is wall time (`--stop-after`, seconds). OpenTuner checks it between evaluations, so
the run can go over by at most one evaluation; `--timeout 300` caps a single evaluation
(some random configs are very slow: one smoke-test evaluation took 549 s). Use the same
budget for the LLM-guided run later. Ctrl+C is safe: `trials.jsonl` and `REPORT.md` are
written after every evaluation; `best_config.json` at the end (after Ctrl+C: the best so far).

Output: `runs/<…_opentune-base_throughput>/` and `runs/<…_opentune-base_latency>/`
- `trials.jsonl`: one line per evaluation (config, measurement, score, `elapsed_s`,
  `finished_at`): the data for the progress plot.
- `best_config.json`: the best config, for step 3.
- `progress.png`: score per evaluation and best so far (also after Ctrl+C). Re-plot any run:
  `python plot_opentune.py runs/<…_opentune-base_…>/trials.jsonl`.

## 2b. Current method comparison (GPU, Qwen 0.8B; since 2026-11-30)

Every run measures its own baseline first (1 discarded warm-up + 5 default-config runs, `baseline.json`
in the run folder; no `--baseline` needed) and then tunes for `--budget-s` seconds of tuning time
(the baseline is not counted; the LLM call and a warm-up are). `--stop-after 3600` is only a safety cap.
Run them one after another, never in parallel. About 33 min each.

Plain OpenTuner:

```bash
source ~/.venvs/cse592/bin/activate;
python run_opentune_base.py --platform windows --model /mnt/c/Users/ckowk/llama-b11429-win-vulkan/Qwen3.5-0.8B-Q8_0.gguf --objective throughput --timeout 300 --budget-s 1800 --stop-after 3600;
```

LLM restrict, up front (LLM call first, then OpenTuner on the reduced space). `--llm claude` or `--llm gemini`;
`--prompt` defaults to `prompts/my-prompt.txt`, the alternative is `prompts/p2-disasters.txt`:

```bash
source ~/.venvs/cse592/bin/activate;
python run_with_llm.py --platform windows --model /mnt/c/Users/ckowk/llama-b11429-win-vulkan/Qwen3.5-0.8B-Q8_0.gguf --objective throughput --timeout 300 --budget-s 1800 --stop-after 3600 --llm claude;
python run_with_llm.py --platform windows --model /mnt/c/Users/ckowk/llama-b11429-win-vulkan/Qwen3.5-0.8B-Q8_0.gguf --objective throughput --timeout 300 --budget-s 1800 --stop-after 3600 --llm claude --prompt prompts/p2-disasters.txt;
```

LLM restrict after a 20% warm-up (plain OpenTuner for 20% of the budget, then the LLM call with that
history, then OpenTuner on the reduced space for the rest): add `--warmup-frac 0.2`:

```bash
source ~/.venvs/cse592/bin/activate;
python run_with_llm.py --platform windows --model /mnt/c/Users/ckowk/llama-b11429-win-vulkan/Qwen3.5-0.8B-Q8_0.gguf --objective throughput --timeout 300 --budget-s 1800 --stop-after 3600 --llm claude --warmup-frac 0.2;
```

Restrict more than once: `--warmup-frac 0.2,0.5` = restrict at 20% and again at 50% of the budget (each call
sees the full parameter space and every evaluation so far), e.g. a 60-min run:

```bash
source ~/.venvs/cse592/bin/activate;
python run_with_llm.py --platform windows --model /mnt/c/Users/ckowk/llama-b11429-win-vulkan/Qwen3.5-0.8B-Q8_0.gguf --objective throughput --timeout 300 --budget-s 3600 --stop-after 7200 --llm claude --warmup-frac 0.2,0.5;
```

(10% was too early on Qwen: only 7 evaluations of history, and the LLM removed the winning settings.)

Only the LLM's space, no tuning (to look at a prompt's answer): add `--space-only`. Output folder:
`runs/<…_llm-restrict[-20pct]-<claude|gemini>_throughput>/` with `llm_restrict.md` (each pin / range with the
LLM's reason), `space.json`, `request.json`, `response.json`, and the usual OpenTuner files.
Gemini (free tier) is often overloaded in US daytime: failed calls are retried for up to ~50 min and that
waiting is not counted; night runs work best.

## 2c. LLM search (LLM as one more technique inside OpenTuner's bandit; new, not yet tested on real runs)

Same in-run baseline and `--budget-s` as above. `--llm claude` or `--llm gemini`; prompt `prompts/search.txt`.
Each LLM turn is one LLM call (one configuration); its time counts against the budget.

```bash
source ~/.venvs/cse592/bin/activate;
python run_llm_search.py --platform windows --model /mnt/c/Users/ckowk/llama-b11429-win-vulkan/Qwen3.5-0.8B-Q8_0.gguf --objective throughput --timeout 300 --budget-s 1800 --stop-after 3600 --llm claude;
```

Output folder `runs/<…_llm-search-<claude|gemini>_throughput>/`: the usual OpenTuner files (`requestor`
"LLMSearch" in `trials.jsonl` = the LLM's configs), `llm_calls.jsonl` (time, tokens, proposed changes, reason
per call) and `llm_calls/` (exact request and response of every call).

## 2d. Test plan stages — full runbook: `testplan/README.md`

Edit the first three lines of `testplan/common.sh` (platform, model, repeats), then one stage at a time from
`ai_workloads/` (stage 1 ~8.5 h, stage 2 ~11.5 h, stage 3 ~10 h at 3 repeats; stage 4 minutes):

```bash
source ~/.venvs/cse592/bin/activate;
bash testplan/stage1_core.sh;
bash testplan/stage2_sweep_multi.sh 0.2;
bash testplan/stage3_prompts.sh 0.2 0.2,0.5;
bash testplan/stage4_llms.sh runs/<a plain opentune-base run folder from stage 1>;
python testplan/analyze.py --platform linux-desktop --model Qwen3.5-0.8B-Q8_0 --since <first stage-1 timestamp>;
```

The arguments of stages 2-4 are examples (best single restrict fraction, best schedule, a plain run folder).
Restrict up front is `--warmup-frac 0` (the default), folder `…_llm-restrict-0pct-<llm>_…`.

## 3. perf profiles

Each run is about 200–250 s (estimate). Run for the default config and for each best config.
The folder name gets the config name automatically (`default`, `best-throughput`, `best-latency`).

```bash
python run_perf.py stat   -n 512 --reps 10
python run_perf.py record -n 512 --reps 10
python run_perf.py stat   -n 512 --reps 10 --config runs/<…_opentune-base_throughput>/best_config.json
python run_perf.py record -n 512 --reps 10 --config runs/<…_opentune-base_throughput>/best_config.json
python run_perf.py stat   -n 512 --reps 10 --config runs/<…_opentune-base_latency>/best_config.json
python run_perf.py record -n 512 --reps 10 --config runs/<…_opentune-base_latency>/best_config.json
```

`stat` computes IPC, miss rates and events per 1000 instructions per interval, drops the
first interval, then summarises. Raw counts stay in `perf_stat.csv` / `intervals.csv`.

`stat` also writes `perf_stat.png`: IPC, branch miss %, hardware events per 1000 instructions, software
events (page faults, ...) per second, each per interval over time (first interval
dropped). To re-plot any raw perf stat CSV: `python plot_perf.py <perf_stat.csv> [out.png]`.

- First, once per WSL boot: `sudo sysctl kernel.perf_event_paranoid=1`. With the default (2)
  perf counts user space only, so context switches and CPU migrations are always 0.
  Use the same setting for base and best (it also changes cycles/instructions slightly).
- Check the `wall s` the first perf run reports. If it is well under 200 s, raise `--reps`.
- `record` also writes `flamegraph.svg` (open in a browser; hover for names). For function
  names in llama.cpp's libraries WSL's own perf is not enough; once, without sudo:
  `mkdir ~/perf-ubuntu && cd ~/perf-ubuntu && apt download linux-perf && dpkg-deb -x linux-perf_*.deb .`
  Re-plot: `python plot_perf.py runs/<…_perf-record>/perf.data`.
- Under WSL perf has only generic events (cycles, instructions, cache/branch/L1d/dTLB
  misses, front-end stalls): no energy, no real CPU frequency, no memory bandwidth.
