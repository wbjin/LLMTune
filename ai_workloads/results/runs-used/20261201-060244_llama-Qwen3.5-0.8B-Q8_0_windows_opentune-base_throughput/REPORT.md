# 20261201-060244_llama-Qwen3.5-0.8B-Q8_0_windows_opentune-base_throughput

**OPENTUNE BASE: plain OpenTuner search over the default knob registry.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Qwen3.5-0.8B-Q8_0.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 25 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, n_gpu_layers, device, flash_attn, no_kv_offload, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_prefer_host_memory, vk_disable_host_visible_vidmem, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): none
- space file: none (default registry); seeds: defaults + 0
- system knobs tuned: no
- budget: test-limit none, stop-after 3600.0s, budget-s 1800s (tuning time)

## Baseline

- source: measured at the start of this run: mean of 5/5 default-config trials, 44.4 s, not in the tuning time (baseline.json)
- gen   97.92 tok/s | prompt   6286.4 tok/s | TTFT  0.081 s |   10.2 ms/token | wall    8 s

## Progress

- evaluations executed: 96 ok, 24 failed/rejected, 30.0 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **2.133** (baseline = 1.000)
- changed vs default: {'poll': 93, 'ubatch': 32, 'no_op_offload': True, 'no_host': True, 'repack': False, 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True, 'vk_disable_mmvq': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 6286.434 | 1747.376 | -72.2% (worse) |
| tg_tps (tok/s, higher is better) | 97.920 | 208.823 | +113.3% (better) |
| ttft_s (s, lower is better) | 0.081 | 0.293 | +259.8% (worse) |
| tpot_ms (ms, lower is better) | 10.213 | 4.789 | -53.1% (better) |
| wall_s (s, lower is better) | 8.327 | 6.127 | -26.4% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 2.133 | 208.82 | 1747.4 | 0.293 | 4.8 | 6 | {'poll': 93, 'ubatch': 32, 'no_op_offload': True, 'no_host': True, 'repack': False, 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True, 'vk_disable_mmvq': True} |
| 2.127 | 208.26 | 1752.8 | 0.292 | 4.8 | 6 | {'poll': 93, 'ubatch': 32, 'flash_attn': 'on', 'no_op_offload': True, 'no_host': True, 'repack': False, 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True, 'vk_disable_mmvq': True} |
| 2.126 | 208.20 | 1740.5 | 0.294 | 4.8 | 6 | {'poll': 93, 'ubatch': 32, 'flash_attn': 'on', 'no_op_offload': True, 'no_host': True, 'repack': False, 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True, 'vk_disable_mmvq': True} |
| 2.122 | 207.82 | 1752.9 | 0.292 | 4.8 | 6 | {'poll': 93, 'ubatch': 32, 'flash_attn': 'on', 'no_op_offload': True, 'no_host': True, 'repack': False, 'load_mode': 'mlock', 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True, 'vk_disable_mmvq': True} |
| 2.122 | 207.76 | 1746.8 | 0.293 | 4.8 | 6 | {'poll': 67, 'ubatch': 32, 'n_gpu_layers': 66, 'flash_attn': 'on', 'no_op_offload': True, 'no_host': True, 'repack': False, 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True, 'vk_disable_mmvq': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.12 0.12 0.14
