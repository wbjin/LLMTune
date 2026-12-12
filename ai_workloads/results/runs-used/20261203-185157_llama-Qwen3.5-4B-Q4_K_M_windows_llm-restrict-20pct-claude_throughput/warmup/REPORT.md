# warmup

**OPENTUNE BASE: plain OpenTuner search over the default knob registry.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Qwen3.5-4B-Q4_K_M.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 25 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, n_gpu_layers, device, flash_attn, no_kv_offload, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_prefer_host_memory, vk_disable_host_visible_vidmem, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): none
- space file: none (default registry); seeds: defaults + 0
- system knobs tuned: no
- budget: test-limit none, stop-after 3600.0s, budget-s 360s (tuning time)

## Baseline

- source: measured at the start of this run: mean of 5/5 default-config trials, 116.0 s, not in the tuning time (baseline.json)
- gen   37.53 tok/s | prompt   1479.7 tok/s | TTFT  0.346 s |   26.6 ms/token | wall   22 s

## Progress

- evaluations executed: 6 ok, 7 failed/rejected, 6.2 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **1.001** (baseline = 1.000)
- changed vs default: {'ubatch': 64, 'load_mode': 'mmap'}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 1479.714 | 359.755 | -75.7% (worse) |
| tg_tps (tok/s, higher is better) | 37.529 | 37.582 | +0.1% (better) |
| ttft_s (s, lower is better) | 0.346 | 1.423 | +311.3% (worse) |
| tpot_ms (ms, lower is better) | 26.646 | 26.609 | -0.1% (better) |
| wall_s (s, lower is better) | 21.829 | 28.359 | +29.9% (worse) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 1.001 | 37.58 | 359.8 | 1.423 | 26.6 | 28 | {'ubatch': 64, 'load_mode': 'mmap'} |
| 1.001 | 37.56 | 1479.2 | 0.346 | 26.6 | 22 | {'cpu_disable_fusion': True} |
| 0.999 | 37.50 | 1481.6 | 0.346 | 26.7 | 22 | defaults |
| 0.999 | 37.48 | 1482.2 | 0.345 | 26.7 | 22 | {'threads': 24, 'poll': 49, 'repack': False} |
| 0.537 | 20.14 | 506.2 | 1.011 | 49.7 | 41 | {'ubatch': 64, 'no_kv_offload': True, 'load_mode': 'mmap', 'cpu_disable_fusion': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.12 0.13 0.40
