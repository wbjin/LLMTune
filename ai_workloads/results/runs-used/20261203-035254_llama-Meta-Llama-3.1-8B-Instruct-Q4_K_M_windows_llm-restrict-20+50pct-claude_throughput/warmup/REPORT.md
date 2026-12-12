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
- gen   68.99 tok/s | prompt    749.7 tok/s | TTFT  0.683 s |   14.5 ms/token | wall   15 s

## Progress

- evaluations executed: 7 ok, 10 failed/rejected, 6.2 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **1.000** (baseline = 1.000)
- changed vs default: nothing

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 749.668 | 749.883 | +0.0% (better) |
| tg_tps (tok/s, higher is better) | 68.994 | 68.997 | +0.0% (better) |
| ttft_s (s, lower is better) | 0.683 | 0.683 | -0.0% (better) |
| tpot_ms (ms, lower is better) | 14.494 | 14.493 | -0.0% (better) |
| wall_s (s, lower is better) | 15.480 | 15.463 | -0.1% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 1.000 | 69.00 | 749.9 | 0.683 | 14.5 | 15 | defaults |
| 1.000 | 68.97 | 798.0 | 0.642 | 14.5 | 15 | {'poll': 61, 'cpu_tiled_mm': True, 'cpu_disable_fusion': True, 'vk_disable_f16': True} |
| 0.995 | 68.63 | 750.5 | 0.682 | 14.6 | 14 | {'n_gpu_layers': 87, 'load_mode': 'mlock', 'vk_disable_async': True} |
| 0.969 | 66.84 | 699.3 | 0.732 | 15.0 | 14 | {'threads': 20, 'load_mode': 'none', 'poll': 46, 'repack': False, 'batch': 512, 'flash_attn': 'on', 'vk_disable_graph_optimize': True, 'prio': '2', 'n_gpu_layers': 93, 'vk_disable_host_visible_vidmem': True, 'vk_disable_async': True, 'no_op_offload': True, 'cpu_mask': '0x55555555', 'ubatch': 256} |
| 0.936 | 64.59 | 746.1 | 0.686 | 15.5 | 16 | {'poll': 52, 'prio': '2', 'repack': False, 'vk_disable_fusion': True, 'vk_disable_async': True, 'vk_force_mmvq': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.33 0.18 0.13
