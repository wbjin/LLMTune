# warmup

**OPENTUNE BASE: plain OpenTuner search over the default knob registry.**

## Setup

- objective: `throughput`: score = images/s / baseline images/s (1.0 = baseline, higher is better)
- workload: ONNX Runtime inference (ort_bench.py), model resnet50-v1-12.onnx: batch 1, 2.0 s warm-up, then 5 timed repetitions of 2.0 s; images/s
- search space: 16 knobs: ep, intra_op_threads, inter_op_threads, execution_mode, graph_opt, mem_pattern, cpu_mem_arena, allow_spinning, dynamic_block_base, disable_prepacking, fix_batch_dim, io_binding, dml_perf_pref, dml_disable_metacommands, dml_disable_graph_fusion, prio
- pinned (every evaluation): none
- space file: none (default registry); seeds: defaults + 0
- system knobs tuned: no
- budget: test-limit none, stop-after 3600.0s, budget-s 360s (tuning time)

## Baseline

- source: measured at the start of this run: mean of 5/5 default-config trials, 67.4 s, not in the tuning time (baseline.json)
-    325.9 images/s | latency   3.07 ms | wall   13 s

## Progress

- evaluations executed: 18 ok, 2 failed/rejected, 6.0 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **1.324** (baseline = 1.000)
- changed vs default: {'intra_op_threads': 3, 'inter_op_threads': 7, 'mem_pattern': False, 'allow_spinning': False, 'dynamic_block_base': 6, 'fix_batch_dim': True, 'dml_perf_pref': 'minimum_power', 'dml_disable_metacommands': True, 'prio': 'high'}

| metric | baseline | best | change |
|---|---|---|---|
| tg_tps (tok/s, higher is better) | 325.908 | 431.525 | +32.4% (better) |
| ttft_s (s, lower is better) | 0.003 | 0.002 | -24.5% (better) |
| tpot_ms (ms, lower is better) | 3.068 | 2.317 | -24.5% (better) |
| wall_s (s, lower is better) | 12.582 | 12.863 | +2.2% (worse) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 1.324 | 431.52 | 0.0 | 0.002 | 2.3 | 13 | {'intra_op_threads': 3, 'inter_op_threads': 7, 'mem_pattern': False, 'allow_spinning': False, 'dynamic_block_base': 6, 'fix_batch_dim': True, 'dml_perf_pref': 'minimum_power', 'dml_disable_metacommands': True, 'prio': 'high'} |
| 1.324 | 431.37 | 0.0 | 0.002 | 2.3 | 40 | {'intra_op_threads': 19, 'inter_op_threads': 1, 'cpu_mem_arena': False, 'allow_spinning': False, 'dynamic_block_base': 1, 'disable_prepacking': True, 'fix_batch_dim': True, 'io_binding': True, 'dml_perf_pref': 'high_performance', 'dml_disable_graph_fusion': True} |
| 1.319 | 430.02 | 0.0 | 0.002 | 2.3 | 41 | {'intra_op_threads': 26, 'inter_op_threads': 11, 'cpu_mem_arena': False, 'allow_spinning': False, 'dynamic_block_base': 5, 'fix_batch_dim': True, 'io_binding': True, 'dml_disable_graph_fusion': True, 'prio': 'above_normal'} |
| 1.318 | 429.44 | 0.0 | 0.002 | 2.3 | 13 | {'intra_op_threads': 10, 'inter_op_threads': 7, 'mem_pattern': False, 'allow_spinning': False, 'dynamic_block_base': 5, 'fix_batch_dim': True, 'dml_perf_pref': 'minimum_power', 'dml_disable_metacommands': True, 'prio': 'high'} |
| 1.316 | 428.94 | 0.0 | 0.002 | 2.3 | 12 | {'intra_op_threads': 3, 'inter_op_threads': 7, 'allow_spinning': False, 'dynamic_block_base': 6, 'fix_batch_dim': True, 'dml_perf_pref': 'minimum_power', 'dml_disable_metacommands': True, 'prio': 'high'} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.13 0.14 0.11
