# 20261130-024416_llama-Qwen3.5-0.8B-Q8_0_windows_opentune-base_throughput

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

- source: measured at the start of this run: mean of 5/5 default-config trials, 45.7 s, not in the tuning time (baseline.json)
- gen   96.20 tok/s | prompt   6197.1 tok/s | TTFT  0.083 s |   10.4 ms/token | wall    8 s

## Progress

- evaluations executed: 83 ok, 26 failed/rejected, 30.1 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **2.137** (baseline = 1.000)
- changed vs default: {'threads': 30, 'cpu_mask': '0x5555', 'poll': 59, 'ubatch': 256, 'n_gpu_layers': 88, 'flash_attn': 'on', 'no_host': True, 'repack': False, 'load_mode': 'none', 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 6197.080 | 5580.242 | -10.0% (worse) |
| tg_tps (tok/s, higher is better) | 96.199 | 205.611 | +113.7% (better) |
| ttft_s (s, lower is better) | 0.083 | 0.092 | +11.1% (worse) |
| tpot_ms (ms, lower is better) | 10.395 | 4.864 | -53.2% (better) |
| wall_s (s, lower is better) | 8.494 | 4.609 | -45.7% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 2.137 | 205.61 | 5580.2 | 0.092 | 4.9 | 5 | {'threads': 30, 'cpu_mask': '0x5555', 'poll': 59, 'ubatch': 256, 'n_gpu_layers': 88, 'flash_attn': 'on', 'no_host': True, 'repack': False, 'load_mode': 'none', 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True} |
| 2.137 | 205.58 | 5641.2 | 0.091 | 4.9 | 5 | {'threads': 30, 'cpu_mask': '0x5555', 'poll': 59, 'prio': '1', 'ubatch': 256, 'n_gpu_layers': 88, 'flash_attn': 'on', 'no_host': True, 'repack': False, 'load_mode': 'none', 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True} |
| 2.129 | 204.83 | 3219.2 | 0.159 | 4.9 | 5 | {'threads': 30, 'cpu_mask': '0x5555', 'poll': 59, 'ubatch': 64, 'n_gpu_layers': 88, 'flash_attn': 'on', 'no_host': True, 'repack': False, 'load_mode': 'none', 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_mmvq': True} |
| 2.121 | 204.00 | 5566.4 | 0.092 | 4.9 | 5 | {'threads': 30, 'cpu_mask': '0xFFFFFFFF', 'poll': 59, 'batch': 4096, 'ubatch': 256, 'n_gpu_layers': 88, 'flash_attn': 'on', 'no_host': True, 'repack': False, 'load_mode': 'none', 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True} |
| 2.117 | 203.64 | 5552.6 | 0.092 | 4.9 | 5 | {'threads': 30, 'cpu_mask': '0x5555', 'poll': 59, 'ubatch': 256, 'n_gpu_layers': 88, 'flash_attn': 'on', 'no_host': True, 'load_mode': 'none', 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.22 0.19 0.18
