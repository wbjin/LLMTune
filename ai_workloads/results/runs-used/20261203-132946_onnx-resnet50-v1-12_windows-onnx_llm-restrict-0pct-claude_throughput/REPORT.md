# 20261203-132946_onnx-resnet50-v1-12_windows-onnx_llm-restrict-0pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

## Setup

- objective: `throughput`: score = images/s / baseline images/s (1.0 = baseline, higher is better)
- workload: ONNX Runtime inference (ort_bench.py), model resnet50-v1-12.onnx: batch 1, 2.0 s warm-up, then 5 timed repetitions of 2.0 s; images/s
- search space: 14 knobs: ep, intra_op_threads, inter_op_threads, execution_mode, graph_opt, mem_pattern, cpu_mem_arena, allow_spinning, dynamic_block_base, fix_batch_dim, io_binding, dml_perf_pref, dml_disable_graph_fusion, prio
- pinned (every evaluation): {'disable_prepacking': False, 'dml_disable_metacommands': False}
- space file: <project>/LLMTune/ai_workloads/runs/20261203-132946_onnx-resnet50-v1-12_windows-onnx_llm-restrict-0pct-claude_throughput/space.json; seeds: defaults + 0
- system knobs tuned: no
- LLM restrict: claude (claude-opus-5-5), LLM call 16.3 s, 5897 tokens in, 1770 out (not in the elapsed time below; see llm_restrict.md)
- budget: test-limit none, stop-after 3600.0s, budget-s 1800s (tuning time)

## Baseline

- source: measured at the start of this run: mean of 5/5 default-config trials, 67.4 s, not in the tuning time (baseline.json)
-    326.6 images/s | latency   3.06 ms | wall   13 s

## Progress

- evaluations executed: 61 ok, 8 failed/rejected, 29.8 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **1.328** (baseline = 1.000)
- changed vs default: {'intra_op_threads': 5, 'inter_op_threads': 1, 'mem_pattern': False, 'fix_batch_dim': True, 'io_binding': True, 'dml_disable_graph_fusion': True}

| metric | baseline | best | change |
|---|---|---|---|
| tg_tps (tok/s, higher is better) | 326.633 | 433.790 | +32.8% (better) |
| ttft_s (s, lower is better) | 0.003 | 0.002 | -24.7% (better) |
| tpot_ms (ms, lower is better) | 3.062 | 2.305 | -24.7% (better) |
| wall_s (s, lower is better) | 12.577 | 39.579 | +214.7% (worse) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 1.328 | 433.79 | 0.0 | 0.002 | 2.3 | 40 | {'intra_op_threads': 5, 'inter_op_threads': 1, 'mem_pattern': False, 'fix_batch_dim': True, 'io_binding': True, 'dml_disable_graph_fusion': True} |
| 1.323 | 432.20 | 0.0 | 0.002 | 2.3 | 41 | {'intra_op_threads': 5, 'inter_op_threads': 1, 'execution_mode': 'parallel', 'mem_pattern': False, 'fix_batch_dim': True, 'io_binding': True, 'dml_disable_graph_fusion': True} |
| 1.322 | 431.70 | 0.0 | 0.002 | 2.3 | 39 | {'inter_op_threads': 16, 'dml_disable_graph_fusion': True, 'allow_spinning': False, 'intra_op_threads': 4, 'io_binding': True, 'mem_pattern': False, 'cpu_mem_arena': False, 'dml_perf_pref': 'minimum_power', 'prio': 'high'} |
| 1.320 | 431.29 | 0.0 | 0.002 | 2.3 | 40 | {'intra_op_threads': 27, 'inter_op_threads': 1, 'fix_batch_dim': True, 'io_binding': True, 'dml_disable_graph_fusion': True} |
| 1.320 | 431.09 | 0.0 | 0.002 | 2.3 | 39 | {'intra_op_threads': 6, 'inter_op_threads': 3, 'mem_pattern': False, 'dynamic_block_base': 3, 'io_binding': True, 'dml_disable_graph_fusion': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.29 0.17 0.18
