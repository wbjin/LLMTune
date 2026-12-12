# 20261130-225419_llama-Qwen3.5-0.8B-Q8_0_windows_opentune-base_throughput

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

- source: measured at the start of this run: mean of 5/5 default-config trials, 44.6 s, not in the tuning time (baseline.json)
- gen   97.92 tok/s | prompt   5963.6 tok/s | TTFT  0.086 s |   10.2 ms/token | wall    8 s

## Progress

- evaluations executed: 116 ok, 16 failed/rejected, 30.1 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **2.121** (baseline = 1.000)
- changed vs default: {'threads': 19, 'cpu_mask': '0x5555', 'poll': 39, 'prio': '2', 'batch': 512, 'n_gpu_layers': 93, 'flash_attn': 'off', 'no_host': True, 'repack': False, 'cpu_tiled_mm': True, 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 5963.579 | 6544.338 | +9.7% (better) |
| tg_tps (tok/s, higher is better) | 97.921 | 207.720 | +112.1% (better) |
| ttft_s (s, lower is better) | 0.086 | 0.078 | -8.9% (better) |
| tpot_ms (ms, lower is better) | 10.213 | 4.814 | -52.9% (better) |
| wall_s (s, lower is better) | 8.355 | 4.775 | -42.8% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 2.121 | 207.72 | 6544.3 | 0.078 | 4.8 | 5 | {'threads': 19, 'cpu_mask': '0x5555', 'poll': 39, 'prio': '2', 'batch': 512, 'n_gpu_layers': 93, 'flash_attn': 'off', 'no_host': True, 'repack': False, 'cpu_tiled_mm': True, 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True} |
| 2.114 | 207.00 | 6560.9 | 0.078 | 4.8 | 5 | {'threads': 19, 'cpu_mask': '0x5555', 'poll': 23, 'prio': '2', 'n_gpu_layers': 93, 'flash_attn': 'off', 'no_host': True, 'repack': False, 'cpu_tiled_mm': True, 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True} |
| 2.106 | 206.27 | 6565.2 | 0.078 | 4.8 | 5 | {'threads': 19, 'cpu_mask': '0x5555', 'cpu_strict': True, 'poll': 23, 'n_gpu_layers': 93, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'repack': False, 'cpu_tiled_mm': True, 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True} |
| 2.105 | 206.15 | 6537.1 | 0.078 | 4.9 | 5 | {'threads': 19, 'cpu_mask': '0x5555', 'poll': 23, 'n_gpu_layers': 93, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'repack': False, 'cpu_tiled_mm': True, 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True} |
| 2.105 | 206.14 | 6541.6 | 0.078 | 4.9 | 5 | {'threads': 14, 'cpu_mask': '0x5555', 'poll': 15, 'n_gpu_layers': 93, 'flash_attn': 'off', 'no_host': True, 'repack': False, 'load_mode': 'mmap', 'cpu_tiled_mm': True, 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.06 0.10 0.09
