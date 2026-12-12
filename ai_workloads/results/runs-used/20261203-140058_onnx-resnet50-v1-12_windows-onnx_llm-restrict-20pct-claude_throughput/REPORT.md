# 20261203-140058_onnx-resnet50-v1-12_windows-onnx_llm-restrict-20pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

## Setup

- objective: `throughput`: score = images/s / baseline images/s (1.0 = baseline, higher is better)
- workload: ONNX Runtime inference (ort_bench.py), model resnet50-v1-12.onnx: batch 1, 2.0 s warm-up, then 5 timed repetitions of 2.0 s; images/s
- search space: 11 knobs: intra_op_threads, graph_opt, mem_pattern, cpu_mem_arena, allow_spinning, dynamic_block_base, disable_prepacking, dml_perf_pref, dml_disable_metacommands, dml_disable_graph_fusion, prio
- pinned (every evaluation): {'ep': 'dml', 'fix_batch_dim': True, 'io_binding': False, 'execution_mode': 'sequential', 'inter_op_threads': 0}
- space file: <project>/LLMTune/ai_workloads/runs/20261203-140058_onnx-resnet50-v1-12_windows-onnx_llm-restrict-20pct-claude_throughput/space.json; seeds: defaults + 1
- system knobs tuned: no
- LLM restrict: claude (claude-opus-5-5), LLM call 18.4 s, 24766 tokens in, 2022 out (not in the elapsed time below; see llm_restrict.md)
- budget: test-limit none, stop-after 3600.0s, budget-s 1800s (tuning time)

## Baseline

- source: <project>/LLMTune/ai_workloads/runs/20261203-140058_onnx-resnet50-v1-12_windows-onnx_llm-restrict-20pct-claude_throughput/warmup/baseline.json (in-run baseline run, mean of 5 trials)
-    325.9 images/s | latency   3.07 ms | wall   13 s

## Progress

- evaluations executed: 114 ok, 0 failed/rejected, 23.8 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **1.322** (baseline = 1.000)
- changed vs default: {'fix_batch_dim': True, 'intra_op_threads': 28, 'graph_opt': 'extended', 'cpu_mem_arena': False, 'allow_spinning': False, 'dynamic_block_base': 14, 'dml_perf_pref': 'minimum_power', 'dml_disable_metacommands': True, 'prio': 'above_normal'}

| metric | baseline | best | change |
|---|---|---|---|
| tg_tps (tok/s, higher is better) | 325.908 | 430.771 | +32.2% (better) |
| ttft_s (s, lower is better) | 0.003 | 0.002 | -24.3% (better) |
| tpot_ms (ms, lower is better) | 3.068 | 2.321 | -24.3% (better) |
| wall_s (s, lower is better) | 12.582 | 11.957 | -5.0% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 1.322 | 430.77 | 0.0 | 0.002 | 2.3 | 12 | {'fix_batch_dim': True, 'intra_op_threads': 28, 'graph_opt': 'extended', 'cpu_mem_arena': False, 'allow_spinning': False, 'dynamic_block_base': 14, 'dml_perf_pref': 'minimum_power', 'dml_disable_metacommands': True, 'prio': 'above_normal'} |
| 1.321 | 430.68 | 0.0 | 0.002 | 2.3 | 13 | {'fix_batch_dim': True, 'intra_op_threads': 3, 'graph_opt': 'extended', 'mem_pattern': False, 'cpu_mem_arena': False, 'allow_spinning': False, 'dynamic_block_base': 14, 'dml_perf_pref': 'minimum_power', 'dml_disable_metacommands': True, 'prio': 'above_normal'} |
| 1.321 | 430.64 | 0.0 | 0.002 | 2.3 | 13 | {'fix_batch_dim': True, 'intra_op_threads': 5, 'graph_opt': 'extended', 'mem_pattern': False, 'cpu_mem_arena': False, 'allow_spinning': False, 'dynamic_block_base': 14, 'dml_perf_pref': 'minimum_power', 'dml_disable_metacommands': True, 'prio': 'above_normal'} |
| 1.321 | 430.57 | 0.0 | 0.002 | 2.3 | 12 | {'fix_batch_dim': True, 'intra_op_threads': 3, 'graph_opt': 'extended', 'mem_pattern': False, 'cpu_mem_arena': False, 'allow_spinning': False, 'dynamic_block_base': 11, 'dml_perf_pref': 'minimum_power', 'dml_disable_metacommands': True, 'prio': 'above_normal'} |
| 1.321 | 430.52 | 0.0 | 0.002 | 2.3 | 12 | {'fix_batch_dim': True, 'intra_op_threads': 3, 'graph_opt': 'extended', 'mem_pattern': False, 'allow_spinning': False, 'dynamic_block_base': 14, 'dml_perf_pref': 'minimum_power', 'dml_disable_metacommands': True, 'prio': 'above_normal'} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.05 0.12 0.10
