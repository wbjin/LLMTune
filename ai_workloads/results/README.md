# AI workload results used in the report

- `summary-all/`: the summary figures and `SUMMARY.md` (every number behind them), made by `testplan/summary_all.py`.
- `runs-used/`: the 82 tuning runs those figures use (Qwen3.5 0.8B, Qwen3.5 4B, Llama 3.1 8B, ResNet-50; plain OpenTuner,
  LLM-restrict at 0-50% of the budget, LLM-search, LLM agent), plus `prompt-tests/` (the prompt comparison in the appendix).
  Runs that were excluded, incomplete, or not used in the report are left out.

One folder per run: `<start time>_<workload>_<platform>_<method>_<objective>`. Main files:

| file | content |
|---|---|
| `REPORT.md` | summary of the run (setup, baseline, best configuration) |
| `trials.jsonl` | one line per evaluation: configuration, score (throughput relative to the default), elapsed time, error |
| `meta.json` | run settings, search space, baseline measurement, system info |
| `best_config.json` | best configuration found |
| `space.json`, `llm_restrict.md`, `request.json`, `response.json` | LLM-restrict: restricted space, the LLM's answer, the full request/response |
| `warmup/` | LLM-restrict with history: the plain OpenTuner phase before the LLM call |
| `console.log`, `progress.png` | terminal output; score per evaluation and best so far |

User names, host names and local paths are replaced by `USER`, `HOST`, `<project>` and `<downloads>`
(`tools/report/export_results.py` in the course folder).
