# 20261203-150359_onnx-resnet50-v1-12_windows-onnx_llm-search-claude_throughput

**LLM SEARCH: OpenTuner's default bandit ensemble plus an LLM technique (claude, claude-opus-5-5) that proposes one configuration per turn. Prompt: <project>/LLMTune/ai_workloads/prompts/search.txt**

## Setup

- objective: `throughput`: score = images/s / baseline images/s (1.0 = baseline, higher is better)
- workload: ONNX Runtime inference (ort_bench.py), model resnet50-v1-12.onnx: batch 1, 2.0 s warm-up, then 5 timed repetitions of 2.0 s; images/s
- search space: 16 knobs: ep, intra_op_threads, inter_op_threads, execution_mode, graph_opt, mem_pattern, cpu_mem_arena, allow_spinning, dynamic_block_base, disable_prepacking, fix_batch_dim, io_binding, dml_perf_pref, dml_disable_metacommands, dml_disable_graph_fusion, prio
- pinned (every evaluation): none
- space file: none (default registry); seeds: defaults + 0
- system knobs tuned: no
- budget: test-limit none, stop-after 3600.0s, budget-s 1800s (tuning time)

## Baseline

- source: measured at the start of this run: mean of 5/5 default-config trials, 67.4 s, not in the tuning time (baseline.json)
-    326.2 images/s | latency   3.07 ms | wall   13 s

## Progress

- evaluations executed: 63 ok, 4 failed/rejected, 30.4 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **1.369** (baseline = 1.000)
- changed vs default: {'intra_op_threads': 17, 'inter_op_threads': 1, 'mem_pattern': False, 'cpu_mem_arena': False, 'allow_spinning': False, 'dynamic_block_base': 10, 'disable_prepacking': True, 'io_binding': True, 'dml_perf_pref': 'high_performance', 'dml_disable_metacommands': True, 'dml_disable_graph_fusion': True, 'prio': 'high'}

| metric | baseline | best | change |
|---|---|---|---|
| tg_tps (tok/s, higher is better) | 326.174 | 446.565 | +36.9% (better) |
| ttft_s (s, lower is better) | 0.003 | 0.002 | -27.0% (better) |
| tpot_ms (ms, lower is better) | 3.066 | 2.239 | -27.0% (better) |
| wall_s (s, lower is better) | 12.582 | 35.365 | +181.1% (worse) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 1.369 | 446.56 | 0.0 | 0.002 | 2.2 | 35 | {'intra_op_threads': 17, 'inter_op_threads': 1, 'mem_pattern': False, 'cpu_mem_arena': False, 'allow_spinning': False, 'dynamic_block_base': 10, 'disable_prepacking': True, 'io_binding': True, 'dml_perf_pref': 'high_performance', 'dml_disable_metacommands': True, 'dml_disable_graph_fusion': True, 'prio': 'high'} |
| 1.367 | 445.94 | 0.0 | 0.002 | 2.2 | 36 | {'intra_op_threads': 16, 'inter_op_threads': 1, 'mem_pattern': False, 'cpu_mem_arena': False, 'allow_spinning': False, 'dynamic_block_base': 10, 'disable_prepacking': True, 'io_binding': True, 'dml_disable_metacommands': True, 'dml_disable_graph_fusion': True, 'prio': 'high'} |
| 1.366 | 445.48 | 0.0 | 0.002 | 2.2 | 36 | {'intra_op_threads': 8, 'inter_op_threads': 1, 'mem_pattern': False, 'cpu_mem_arena': False, 'allow_spinning': False, 'dynamic_block_base': 10, 'disable_prepacking': True, 'io_binding': True, 'dml_perf_pref': 'high_performance', 'dml_disable_metacommands': True, 'dml_disable_graph_fusion': True, 'prio': 'high'} |
| 1.365 | 445.32 | 0.0 | 0.002 | 2.2 | 36 | {'intra_op_threads': 16, 'inter_op_threads': 1, 'mem_pattern': False, 'cpu_mem_arena': False, 'allow_spinning': False, 'dynamic_block_base': 10, 'disable_prepacking': True, 'io_binding': True, 'dml_disable_metacommands': True} |
| 1.364 | 444.96 | 0.0 | 0.002 | 2.2 | 37 | {'intra_op_threads': 16, 'inter_op_threads': 7, 'mem_pattern': False, 'cpu_mem_arena': False, 'dynamic_block_base': 10, 'disable_prepacking': True, 'io_binding': True, 'dml_perf_pref': 'high_performance', 'dml_disable_metacommands': True, 'dml_disable_graph_fusion': True, 'prio': 'high'} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.14 0.14 0.13
