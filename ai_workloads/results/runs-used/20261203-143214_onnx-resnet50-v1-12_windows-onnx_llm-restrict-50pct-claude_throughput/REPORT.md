# 20261203-143214_onnx-resnet50-v1-12_windows-onnx_llm-restrict-50pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

## Setup

- objective: `throughput`: score = images/s / baseline images/s (1.0 = baseline, higher is better)
- workload: ONNX Runtime inference (ort_bench.py), model resnet50-v1-12.onnx: batch 1, 2.0 s warm-up, then 5 timed repetitions of 2.0 s; images/s
- search space: 13 knobs: intra_op_threads, inter_op_threads, execution_mode, graph_opt, mem_pattern, cpu_mem_arena, allow_spinning, dynamic_block_base, disable_prepacking, dml_perf_pref, dml_disable_metacommands, dml_disable_graph_fusion, prio
- pinned (every evaluation): {'ep': 'dml', 'fix_batch_dim': True, 'io_binding': True}
- space file: <project>/LLMTune/ai_workloads/runs/20261203-143214_onnx-resnet50-v1-12_windows-onnx_llm-restrict-50pct-claude_throughput/space.json; seeds: defaults + 1
- system knobs tuned: no
- LLM restrict: claude (claude-opus-5-5), LLM call 12.1 s, 38767 tokens in, 1208 out (not in the elapsed time below; see llm_restrict.md)
- budget: test-limit none, stop-after 3600.0s, budget-s 1800s (tuning time)

## Baseline

- source: <project>/LLMTune/ai_workloads/runs/20261203-143214_onnx-resnet50-v1-12_windows-onnx_llm-restrict-50pct-claude_throughput/warmup/baseline.json (in-run baseline run, mean of 5 trials)
-    325.3 images/s | latency   3.07 ms | wall   13 s

## Progress

- evaluations executed: 21 ok, 9 failed/rejected, 15.1 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **1.366** (baseline = 1.000)
- changed vs default: {'fix_batch_dim': True, 'io_binding': True, 'dynamic_block_base': 7, 'mem_pattern': False, 'dml_disable_metacommands': True, 'prio': 'high', 'disable_prepacking': True, 'dml_disable_graph_fusion': True, 'inter_op_threads': 14, 'dml_perf_pref': 'minimum_power', 'cpu_mem_arena': False, 'intra_op_threads': 2, 'execution_mode': 'parallel'}

| metric | baseline | best | change |
|---|---|---|---|
| tg_tps (tok/s, higher is better) | 325.278 | 444.359 | +36.6% (better) |
| ttft_s (s, lower is better) | 0.003 | 0.002 | -26.8% (better) |
| tpot_ms (ms, lower is better) | 3.074 | 2.250 | -26.8% (better) |
| wall_s (s, lower is better) | 12.580 | 37.636 | +199.2% (worse) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 1.366 | 444.36 | 0.0 | 0.002 | 2.3 | 38 | {'fix_batch_dim': True, 'io_binding': True, 'dynamic_block_base': 7, 'mem_pattern': False, 'dml_disable_metacommands': True, 'prio': 'high', 'disable_prepacking': True, 'dml_disable_graph_fusion': True, 'inter_op_threads': 14, 'dml_perf_pref': 'minimum_power', 'cpu_mem_arena': False, 'intra_op_threads': 2, 'execution_mode': 'parallel'} |
| 1.365 | 444.14 | 0.0 | 0.002 | 2.3 | 39 | {'fix_batch_dim': True, 'io_binding': True, 'dynamic_block_base': 7, 'mem_pattern': False, 'dml_disable_metacommands': True, 'prio': 'high', 'disable_prepacking': True, 'allow_spinning': False, 'dml_disable_graph_fusion': True, 'inter_op_threads': 14, 'dml_perf_pref': 'minimum_power', 'cpu_mem_arena': False, 'intra_op_threads': 2, 'execution_mode': 'parallel'} |
| 1.362 | 443.01 | 0.0 | 0.002 | 2.3 | 38 | {'fix_batch_dim': True, 'io_binding': True, 'dynamic_block_base': 7, 'mem_pattern': False, 'dml_disable_metacommands': True, 'prio': 'high', 'disable_prepacking': True, 'allow_spinning': False, 'dml_disable_graph_fusion': True, 'inter_op_threads': 6, 'dml_perf_pref': 'minimum_power', 'cpu_mem_arena': False, 'intra_op_threads': 6, 'execution_mode': 'parallel'} |
| 1.360 | 442.22 | 0.0 | 0.002 | 2.3 | 39 | {'fix_batch_dim': True, 'io_binding': True, 'dynamic_block_base': 7, 'mem_pattern': False, 'dml_disable_metacommands': True, 'prio': 'high', 'disable_prepacking': True, 'allow_spinning': False, 'dml_disable_graph_fusion': True, 'inter_op_threads': 7, 'dml_perf_pref': 'minimum_power', 'cpu_mem_arena': False, 'intra_op_threads': 6, 'execution_mode': 'parallel'} |
| 1.355 | 440.85 | 0.0 | 0.002 | 2.3 | 39 | {'fix_batch_dim': True, 'io_binding': True, 'dynamic_block_base': 7, 'mem_pattern': False, 'dml_disable_metacommands': True, 'prio': 'high', 'disable_prepacking': True, 'dml_disable_graph_fusion': True, 'inter_op_threads': 1, 'dml_perf_pref': 'minimum_power', 'cpu_mem_arena': False, 'intra_op_threads': 2, 'execution_mode': 'parallel'} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.20 0.21 0.13
