# Test plan and runbook: LLM-assisted tuning vs plain OpenTuner

Written for a new Claude Code session (or a person) that has to set up a machine, run the final experiments and
produce the results, without the history of earlier sessions. Read all of it once before starting.

## 1. What is being measured

Workload: llama.cpp `llama bench` (512-token prompt, 128 generated tokens, 5 repetitions per evaluation) on the
desktop GPU (RX 6750 XT, Vulkan). Model: **Qwen3.5-0.8B-Q8_0** (fast: ~4-10 evaluations/min, gains up to ~2.2x).
Objective: generation throughput (tok/s), scored as speed / in-run baseline speed.

Methods (all on the same parameter space, the llama.cpp knobs of `params/llama.toml` + the platform file):

| name in results | script | what it does |
|---|---|---|
| plain OpenTuner | `run_opentune_base.py` | OpenTuner's default bandit of 4 search techniques |
| restrict at P% | `run_with_llm.py --warmup-frac P` | plain OpenTuner until P% of the budget, then ONE LLM call pins parameters / narrows ranges (seeing all results so far), then OpenTuner on that reduced space. `0` = before any tuning. `0.2,0.5` = a call at 20% and again at 50% (each call sees the full space and all results). Prompt: `prompts/my-prompt.txt` (default) |
| LLM search | `run_llm_search.py` | the LLM is a 5th technique inside OpenTuner's bandit: when the bandit gives it a turn, one LLM call returns one configuration (it sees the results so far). Prompt: `prompts/search.txt` |

Every run: **in-run baseline** first (1 discarded short warm-up + 5 default-config runs, `baseline.json`), then
**30 min of tuning** (`--budget-s 1800`, our own clock: baseline not included, LLM call time included; time spent
waiting on failed Gemini calls is NOT included but logged as `llm_retry_wait_s` / `retry_wait_s`).
LLM: Claude (`--llm claude`, Opus via an isolated `claude -p`, uses the Claude Code subscription login).
Gemini (`--llm gemini`) works but its free tier allows only about one LLM-search run of calls per day.

## 2. The questions and the stages

| stage | script | question | runs (REPEATS=3) | time |
|---|---|---|---|---|
| 1 | `stage1_core.sh` | Q1/Q2: plain vs restrict at 0% / 20% vs LLM search; Q3 preview: restrict at 10 / 40 / 50% | 15 | ~8.5 h |
| 2 | `stage2_sweep_multi.sh <best>` | Q3: rest of the 10/40/50% sweep. Q3.5: restricting more than once (20+50, 20+40+60, 20+40+60+80, every 10%, every 10% from the best single %); reference = restrict at 20% | 21 | ~11.5 h |
| 3 | `stage3_prompts.sh <single> <multi>` | Q4: prompt p0-current vs p2-disasters vs my-prompt on the best single % and the best multi schedule; reference = plain from stage 1 | 18 | ~10 h |
| 4 | `stage4_llms.sh <plain run folder>` | Q5: Claude vs Gemini restrict quality, LLM calls only: restrict at 0 / 20 / 50% of a plain run's history, scored by share of bad settings removed and best configs kept | 18 LLM calls | minutes |

Order matters: **stage 1 first**. Its first ~2.2 h give one run of each core method, ~3.9 h add the sweep
preview, and the end gives 3 repeats of the core methods: enough for a first set of report results.
Stages 2-4 take arguments chosen from earlier results:
- `<best>` (stage 2) = the single restrict fraction with the best result in stage 1 (by "~best" time and best speed), e.g. `0.2`
- `<single> <multi>` (stage 3) = best single fraction and best multi schedule from stages 1-2, e.g. `0.2 0.2,0.5`
- `<plain run folder>` (stage 4) = any finished plain OpenTuner run folder from stage 1
Stage 4 takes minutes and needs no tuning: it can run any time after stage 1 (also while nothing else runs).

Q4 does not include LLM search: it has its own prompt (`prompts/search.txt`, built from my-prompt); search versions
of p0 / p2 do not exist.

## 3. Setting up a new machine (native Ubuntu on the desktop)

The project folder is synced by Nextcloud: `final_project/` (with `CLAUDE.md`, `claude.lock`, `LLMTune/`,
`opentuner/`, `tools/`). Python environments and models are NOT synced.

1. **Lock**: read `final_project/CLAUDE.md` first. Before writing any file in `final_project/`, take
   `final_project/claude.lock` as described there (another machine may have a Claude session open).
2. **Python**: Python 3.12+ venv at `~/.venvs/cse592` (all scripts assume this path):
   `python3 -m venv ~/.venvs/cse592 && ~/.venvs/cse592/bin/pip install ./opentuner sqlalchemy matplotlib numpy google-genai`
   (run from `final_project/`; tested versions: OpenTuner 0.8.8, SQLAlchemy 2.1.6, matplotlib 3.11, numpy 2.5,
   google-genai 3.6.1).
3. **OpenTuner patch (required)**: with SQLAlchemy 2.x, OpenTuner re-runs duplicate configurations. In the
   INSTALLED copy `~/.venvs/cse592/lib/python3*/site-packages/opentuner/search/driver.py`, in the loop that adds
   desired results, `self.session.add(dr)` must come right BEFORE `self.session.flush()` (originally it is after the
   duplicate check). Mark it `# TEMP PATCH`. Check: `grep -n "TEMP PATCH" .../opentuner/search/driver.py`.
4. **llama.cpp**: prebuilt release b11429 (commit d81235049), Ubuntu Vulkan x64 build, unified `llama` binary
   (`llama bench ...`). Mesa RADV drives the RX 6750 XT; check with `llama bench --list-devices` (expect Vulkan0).
5. **Model**: copy `Qwen3.5-0.8B-Q8_0.gguf` to the Linux drive (e.g. `~/models/`), not on NTFS. On Windows it is in
   `%USERPROFILE%\llama-b11429-win-vulkan\`.
6. **Platform file**: `params/linux-desktop.toml` is a DRAFT. Fix its `[platform]` paths (llama binary, model),
   check the device name, the SMT sibling numbering for the cpu masks (`lscpu -e`), and run
   `sudo bash ../../tools/probe_wsl.sh` (works on any Linux; output in `tools/probes/`) to see which sysfs knobs
   exist; delete knobs that do not. List the space: `python -m test_helper_functions.knobs --platform linux-desktop --enabled`.
7. **LLMs**: `claude` CLI logged in (`claude -p "hi"` answers). Gemini key in `~/.config/gemini/api_key`
   (one line; never in the repo). The key is the user's; ask for it if it is missing.
8. **perf** (optional, not part of the stages): `sudo sysctl kernel.perf_event_paranoid=1`.
9. **Settings**: edit the first three lines of `testplan/common.sh`:
   `PLATFORM=linux-desktop`, `MODEL=<path to the gguf>`, `REPEATS=3`.

## 4. Check before the real runs (~15 min)

From `LLMTune/ai_workloads/`, with `source ~/.venvs/cse592/bin/activate`:
```bash
python run_baseline.py --platform linux-desktop --model ~/models/Qwen3.5-0.8B-Q8_0.gguf --dry-run;
python run_with_llm.py --platform linux-desktop --model ~/models/Qwen3.5-0.8B-Q8_0.gguf --objective throughput --llm claude --space-only;
python run_llm_search.py --platform linux-desktop --model ~/models/Qwen3.5-0.8B-Q8_0.gguf --objective throughput --timeout 300 --budget-s 300 --stop-after 900 --llm claude;
```
1. the dry run prints a sane `llama bench` command; 2. the LLM answers and `runs/<…_llm-restrict-0pct-claude_…>/llm_restrict.md`
lists pins with reasons; 3. a 5-min LLM-search run finishes, its folder has `console.log`, `trials.jsonl` with
`LLMSearch` evaluations, `llm_calls.jsonl`, `progress.png`. Baseline speed should be ~95-100 tok/s or better
(Windows: 97.6). Delete these test folders afterwards or leave them out with `--since` in the analysis.

## 5. Running

```bash
source ~/.venvs/cse592/bin/activate;
bash testplan/stage1_core.sh;
```
Run stages one at a time, never two in parallel (and nothing else heavy on the machine: CPU/GPU load changes the
measurements). For unattended runs: `setsid nohup bash testplan/stage1_core.sh > /dev/null 2>&1 &`.
- Progress: `runs/testplan-stage1-<date>.txt` lists each run's start / exit (+ last error lines if it failed);
  each run's full output is in its own folder: `runs/<run>/console.log` (`warmup/console.log` for the warm-up).
- A failed run does not stop the stage. Gemini quota errors (429 RESOURCE_EXHAUSTED after all retries) mean the
  daily free quota is used up.
- Stopping: kill the stage script (`pkill -f testplan/stage`), then the current run (`pkill -f "python run_"`).
  Data of finished runs is complete; a killed run is marked INCOMPLETE by the analysis.

## 6. Results

```bash
python testplan/analyze.py --platform linux-desktop --model Qwen3.5-0.8B-Q8_0 --since <timestamp of the first stage-1 run, e.g. 20261202-00>;
```
Writes `runs/analysis-<platform>-<model>/RESULTS.md` (per-method table with mean ± sd, every run with its status)
and three plots (best speed so far over time: core methods, single-restrict sweep, multi-restrict). Read the
"~best" column as "how fast it got close to its best" and "best tok/s" as "how good the best was". Runs whose
status is not ok are listed but not averaged (INVALID / INCOMPLETE / BASELINE / EXCLUDED, see analyze.py);
add known-bad runs to `testplan/exclude.txt` with the reason.
Stage 4 prints its own table (`runs/testplan-stage4-<date>/scores.md`).

The Windows/WSL pilot (2026-11-30 .. 12-01, same model, same methods, some single runs) is in
`runs/overnight-20261201/RESULTS.md` + `plot_*.png`: restrict at 0% got within noise of its best in 4.8 ± 3.4 min
vs 19.0 ± 9.3 for plain (n=4 / 5), with 2.5x the evaluations; LLM search 12.9 ± 7.4 min; a single restrict at 10%
once removed the winning settings and stayed at baseline. Use it to sanity-check the Linux numbers, not to mix with them.

## 7. Rules from the user (also in CLAUDE.md / memory)

- Don't start benchmarks while the user works on the machine or another job runs; ask if unsure. Light work
  (reading, editing, LLM-only calls) is fine.
- Don't change run scripts while a stage is running (each run loads them fresh).
- Every run's output belongs in its own run folder; no shared logs as the only copy.
- Commands for the user to paste go in `RUNNING.md` (source the venv first, full paths, one line each, ending in `;`).
- Don't write the report; present results as tables and plots organised by question, not as a list of runs.
