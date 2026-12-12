# warmup

**OPENTUNE BASE: plain OpenTuner search over the default knob registry.**

## Setup

- objective: `throughput`: score = images/s / baseline images/s (1.0 = baseline, higher is better)
- workload: ONNX Runtime inference (ort_bench.py), model resnet50-v1-12.onnx: batch 1, 2.0 s warm-up, then 5 timed repetitions of 2.0 s; images/s
- search space: 16 knobs: ep, intra_op_threads, inter_op_threads, execution_mode, graph_opt, mem_pattern, cpu_mem_arena, allow_spinning, dynamic_block_base, disable_prepacking, fix_batch_dim, io_binding, dml_perf_pref, dml_disable_metacommands, dml_disable_graph_fusion, prio
- pinned (every evaluation): none
- space file: none (default registry); seeds: defaults + 0
- system knobs tuned: no
- budget: test-limit none, stop-after 3600.0s, budget-s 900s (tuning time)

## Baseline

- source: measured at the start of this run: mean of 5/5 default-config trials, 67.4 s, not in the tuning time (baseline.json)
-    325.3 images/s | latency   3.07 ms | wall   13 s

## Progress

- evaluations executed: 44 ok, 1 failed/rejected, 15.2 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **1.361** (baseline = 1.000)
- changed vs default: {'intra_op_threads': 24, 'inter_op_threads': 14, 'execution_mode': 'parallel', 'graph_opt': 'extended', 'mem_pattern': False, 'cpu_mem_arena': False, 'allow_spinning': False, 'dynamic_block_base': 12, 'fix_batch_dim': True, 'io_binding': True, 'dml_perf_pref': 'minimum_power', 'dml_disable_metacommands': True, 'dml_disable_graph_fusion': True, 'prio': 'high'}

| metric | baseline | best | change |
|---|---|---|---|
| tg_tps (tok/s, higher is better) | 325.278 | 442.851 | +36.1% (better) |
| ttft_s (s, lower is better) | 0.003 | 0.002 | -26.6% (better) |
| tpot_ms (ms, lower is better) | 3.074 | 2.258 | -26.6% (better) |
| wall_s (s, lower is better) | 12.580 | 38.593 | +206.8% (worse) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 1.361 | 442.85 | 0.0 | 0.002 | 2.3 | 39 | {'intra_op_threads': 24, 'inter_op_threads': 14, 'execution_mode': 'parallel', 'graph_opt': 'extended', 'mem_pattern': False, 'cpu_mem_arena': False, 'allow_spinning': False, 'dynamic_block_base': 12, 'fix_batch_dim': True, 'io_binding': True, 'dml_perf_pref': 'minimum_power', 'dml_disable_metacommands': True, 'dml_disable_graph_fusion': True, 'prio': 'high'} |
| 1.361 | 442.63 | 0.0 | 0.002 | 2.3 | 37 | {'intra_op_threads': 24, 'inter_op_threads': 14, 'execution_mode': 'parallel', 'graph_opt': 'extended', 'mem_pattern': False, 'cpu_mem_arena': False, 'allow_spinning': False, 'dynamic_block_base': 12, 'fix_batch_dim': True, 'io_binding': True, 'dml_perf_pref': 'high_performance', 'dml_disable_metacommands': True, 'dml_disable_graph_fusion': True, 'prio': 'high'} |
| 1.358 | 441.61 | 0.0 | 0.002 | 2.3 | 38 | {'intra_op_threads': 24, 'inter_op_threads': 14, 'execution_mode': 'parallel', 'graph_opt': 'extended', 'mem_pattern': False, 'cpu_mem_arena': False, 'allow_spinning': False, 'dynamic_block_base': 6, 'fix_batch_dim': True, 'io_binding': True, 'dml_perf_pref': 'minimum_power', 'dml_disable_metacommands': True, 'dml_disable_graph_fusion': True, 'prio': 'high'} |
| 1.357 | 441.54 | 0.0 | 0.002 | 2.3 | 38 | {'intra_op_threads': 24, 'inter_op_threads': 14, 'execution_mode': 'parallel', 'graph_opt': 'extended', 'cpu_mem_arena': False, 'allow_spinning': False, 'dynamic_block_base': 6, 'fix_batch_dim': True, 'io_binding': True, 'dml_perf_pref': 'minimum_power', 'dml_disable_metacommands': True, 'dml_disable_graph_fusion': True, 'prio': 'high'} |
| 1.357 | 441.28 | 0.0 | 0.002 | 2.3 | 37 | {'intra_op_threads': 24, 'inter_op_threads': 13, 'execution_mode': 'parallel', 'graph_opt': 'extended', 'mem_pattern': False, 'cpu_mem_arena': False, 'dynamic_block_base': 6, 'fix_batch_dim': True, 'io_binding': True, 'dml_perf_pref': 'minimum_power', 'dml_disable_metacommands': True, 'dml_disable_graph_fusion': True, 'prio': 'high'} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.13 0.12 0.09
