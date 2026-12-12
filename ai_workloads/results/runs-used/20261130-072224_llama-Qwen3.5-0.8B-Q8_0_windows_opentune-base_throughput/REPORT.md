# 20261130-072224_llama-Qwen3.5-0.8B-Q8_0_windows_opentune-base_throughput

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

- source: measured at the start of this run: mean of 5/5 default-config trials, 44.8 s, not in the tuning time (baseline.json)
- gen   97.64 tok/s | prompt   5956.7 tok/s | TTFT  0.086 s |   10.2 ms/token | wall    8 s

## Progress

- evaluations executed: 131 ok, 19 failed/rejected, 30.1 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **2.178** (baseline = 1.000)
- changed vs default: {'threads': 11, 'flash_attn': 'off', 'repack': False, 'vk_disable_host_visible_vidmem': True, 'n_gpu_layers': 71, 'cpu_mask': '0xFFFF', 'vk_disable_mmvq': True, 'ubatch': 32, 'vk_disable_f16': True, 'poll': 2}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 5956.747 | 1798.543 | -69.8% (worse) |
| tg_tps (tok/s, higher is better) | 97.644 | 212.670 | +117.8% (better) |
| ttft_s (s, lower is better) | 0.086 | 0.285 | +231.2% (worse) |
| tpot_ms (ms, lower is better) | 10.241 | 4.702 | -54.1% (better) |
| wall_s (s, lower is better) | 8.406 | 5.936 | -29.4% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 2.178 | 212.67 | 1798.5 | 0.285 | 4.7 | 6 | {'threads': 11, 'flash_attn': 'off', 'repack': False, 'vk_disable_host_visible_vidmem': True, 'n_gpu_layers': 71, 'cpu_mask': '0xFFFF', 'vk_disable_mmvq': True, 'ubatch': 32, 'vk_disable_f16': True, 'poll': 2} |
| 2.176 | 212.49 | 1797.4 | 0.285 | 4.7 | 6 | {'threads': 2, 'flash_attn': 'off', 'repack': False, 'vk_disable_host_visible_vidmem': True, 'n_gpu_layers': 71, 'cpu_mask': '0xFFFF', 'ubatch': 32, 'cpu_tiled_mm': True, 'vk_disable_f16': True, 'poll': 2} |
| 2.173 | 212.14 | 1777.8 | 0.288 | 4.7 | 6 | {'threads': 2, 'flash_attn': 'off', 'repack': False, 'vk_disable_host_visible_vidmem': True, 'n_gpu_layers': 71, 'cpu_mask': '0xFFFF', 'vk_disable_mmvq': True, 'ubatch': 32, 'poll': 2} |
| 2.170 | 211.91 | 1776.3 | 0.288 | 4.7 | 6 | {'threads': 2, 'flash_attn': 'off', 'repack': False, 'vk_disable_host_visible_vidmem': True, 'prio': '1', 'n_gpu_layers': 71, 'cpu_mask': '0xFFFF', 'vk_disable_mmvq': True, 'ubatch': 32, 'poll': 2} |
| 2.167 | 211.62 | 1797.5 | 0.285 | 4.7 | 6 | {'threads': 2, 'flash_attn': 'off', 'repack': False, 'vk_disable_host_visible_vidmem': True, 'prio': '1', 'n_gpu_layers': 71, 'cpu_mask': '0xFFFF', 'vk_disable_mmvq': True, 'ubatch': 32, 'vk_disable_f16': True, 'poll': 48} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.14 0.18 0.17
