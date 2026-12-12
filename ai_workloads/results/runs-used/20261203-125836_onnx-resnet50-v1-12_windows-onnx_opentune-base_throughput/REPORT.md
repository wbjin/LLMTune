# 20261203-125836_onnx-resnet50-v1-12_windows-onnx_opentune-base_throughput

**OPENTUNE BASE: plain OpenTuner search over the default knob registry.**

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
-    326.3 images/s | latency   3.06 ms | wall   13 s

## Progress

- evaluations executed: 70 ok, 16 failed/rejected, 30.0 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **1.372** (baseline = 1.000)
- changed vs default: {'dml_disable_metacommands': True, 'disable_prepacking': True, 'inter_op_threads': 8, 'intra_op_threads': 19, 'io_binding': True, 'prio': 'above_normal', 'dynamic_block_base': 16}

| metric | baseline | best | change |
|---|---|---|---|
| tg_tps (tok/s, higher is better) | 326.300 | 447.733 | +37.2% (better) |
| ttft_s (s, lower is better) | 0.003 | 0.002 | -27.1% (better) |
| tpot_ms (ms, lower is better) | 3.065 | 2.233 | -27.1% (better) |
| wall_s (s, lower is better) | 12.577 | 36.396 | +189.4% (worse) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 1.372 | 447.73 | 0.0 | 0.002 | 2.2 | 36 | {'dml_disable_metacommands': True, 'disable_prepacking': True, 'inter_op_threads': 8, 'intra_op_threads': 19, 'io_binding': True, 'prio': 'above_normal', 'dynamic_block_base': 16} |
| 1.365 | 445.53 | 0.0 | 0.002 | 2.2 | 37 | {'dml_disable_metacommands': True, 'inter_op_threads': 7, 'intra_op_threads': 19, 'io_binding': True, 'cpu_mem_arena': False, 'mem_pattern': False, 'prio': 'above_normal', 'dynamic_block_base': 16} |
| 1.365 | 445.50 | 0.0 | 0.002 | 2.2 | 36 | {'dml_disable_metacommands': True, 'disable_prepacking': True, 'inter_op_threads': 8, 'intra_op_threads': 19, 'io_binding': True, 'graph_opt': 'extended', 'prio': 'above_normal', 'dynamic_block_base': 16} |
| 1.364 | 445.09 | 0.0 | 0.002 | 2.2 | 37 | {'dml_disable_metacommands': True, 'disable_prepacking': True, 'inter_op_threads': 8, 'intra_op_threads': 19, 'io_binding': True, 'prio': 'above_normal', 'dynamic_block_base': 16, 'dml_disable_graph_fusion': True} |
| 1.364 | 445.05 | 0.0 | 0.002 | 2.2 | 37 | {'dml_disable_metacommands': True, 'disable_prepacking': True, 'inter_op_threads': 8, 'intra_op_threads': 19, 'execution_mode': 'parallel', 'io_binding': True, 'prio': 'high', 'dynamic_block_base': 16} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.28 0.35 0.29
