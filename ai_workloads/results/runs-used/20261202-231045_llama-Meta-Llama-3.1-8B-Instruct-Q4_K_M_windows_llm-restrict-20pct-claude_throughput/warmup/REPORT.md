# warmup

**OPENTUNE BASE: plain OpenTuner search over the default knob registry.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 25 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, n_gpu_layers, device, flash_attn, no_kv_offload, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_prefer_host_memory, vk_disable_host_visible_vidmem, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): none
- space file: none (default registry); seeds: defaults + 0
- system knobs tuned: no
- budget: test-limit none, stop-after 3600.0s, budget-s 360s (tuning time)

## Baseline

- source: measured at the start of this run: mean of 5/5 default-config trials, 83.5 s, not in the tuning time (baseline.json)
- gen   69.00 tok/s | prompt    750.1 tok/s | TTFT  0.683 s |   14.5 ms/token | wall   15 s

## Progress

- evaluations executed: 3 ok, 9 failed/rejected, 6.2 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **1.000** (baseline = 1.000)
- changed vs default: nothing

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 750.110 | 750.076 | -0.0% (worse) |
| tg_tps (tok/s, higher is better) | 68.995 | 69.001 | +0.0% (better) |
| ttft_s (s, lower is better) | 0.683 | 0.683 | +0.0% (worse) |
| tpot_ms (ms, lower is better) | 14.494 | 14.493 | -0.0% (better) |
| wall_s (s, lower is better) | 15.461 | 15.449 | -0.1% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 1.000 | 69.00 | 750.1 | 0.683 | 14.5 | 15 | defaults |
| 0.994 | 68.59 | 750.8 | 0.682 | 14.6 | 14 | {'no_op_offload': True, 'load_mode': 'mlock', 'vk_disable_async': True} |
| 0.990 | 68.32 | 751.2 | 0.682 | 14.6 | 16 | {'prio': '1', 'ubatch': 2048, 'vk_disable_host_visible_vidmem': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.30 0.19 0.16
