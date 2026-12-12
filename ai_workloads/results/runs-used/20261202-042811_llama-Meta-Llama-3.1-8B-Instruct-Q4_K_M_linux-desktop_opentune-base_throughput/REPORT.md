# 20261202-042811_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_linux-desktop_opentune-base_throughput

**OPENTUNE BASE: plain OpenTuner search over the default knob registry.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 23 knobs: threads, cpu_mask, cpu_strict, poll, batch, ubatch, n_gpu_layers, device, flash_attn, no_kv_offload, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_disable_host_visible_vidmem, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): none
- space file: none (default registry); seeds: defaults + 0
- system knobs tuned: no
- budget: test-limit none, stop-after 3600.0s, budget-s 1800s (tuning time)

## Baseline

- source: measured at the start of this run: mean of 5/5 default-config trials, 91.9 s, not in the tuning time (baseline.json)
- gen   73.41 tok/s | prompt   1060.2 tok/s | TTFT  0.483 s |   13.6 ms/token | wall   13 s

## Progress

- evaluations executed: 100 ok, 29 failed/rejected, 30.0 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **1.036** (baseline = 1.000)
- changed vs default: {'threads': 5, 'cpu_mask': '0xFF00FF', 'poll': 10, 'n_gpu_layers': 98, 'repack': False, 'load_mode': 'mmap', 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True, 'vk_disable_graph_optimize': True, 'vk_disable_mmvq': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 1060.154 | 1035.629 | -2.3% (worse) |
| tg_tps (tok/s, higher is better) | 73.413 | 76.061 | +3.6% (better) |
| ttft_s (s, lower is better) | 0.483 | 0.494 | +2.4% (worse) |
| tpot_ms (ms, lower is better) | 13.622 | 13.147 | -3.5% (better) |
| wall_s (s, lower is better) | 12.668 | 12.402 | -2.1% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 1.036 | 76.06 | 1035.6 | 0.494 | 13.1 | 12 | {'threads': 5, 'cpu_mask': '0xFF00FF', 'poll': 10, 'n_gpu_layers': 98, 'repack': False, 'load_mode': 'mmap', 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True, 'vk_disable_graph_optimize': True, 'vk_disable_mmvq': True} |
| 1.036 | 76.06 | 1036.8 | 0.494 | 13.1 | 12 | {'threads': 5, 'cpu_mask': '0xFF00FF', 'poll': 10, 'n_gpu_layers': 50, 'flash_attn': 'on', 'no_op_offload': True, 'repack': False, 'load_mode': 'mmap+mlock', 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True, 'vk_disable_graph_optimize': True, 'vk_disable_mmvq': True} |
| 1.036 | 76.06 | 1057.4 | 0.484 | 13.1 | 12 | {'threads': 5, 'cpu_mask': '0xFFFFFFFF', 'poll': 17, 'n_gpu_layers': 98, 'no_op_offload': True, 'load_mode': 'mmap', 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_mmvq': True} |
| 1.036 | 76.06 | 1037.4 | 0.494 | 13.1 | 12 | {'threads': 5, 'cpu_mask': '0xFF00FF', 'poll': 88, 'ubatch': 1024, 'n_gpu_layers': 98, 'repack': False, 'load_mode': 'mmap', 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True, 'vk_disable_graph_optimize': True, 'vk_disable_mmvq': True} |
| 1.036 | 76.05 | 1037.5 | 0.494 | 13.1 | 12 | {'threads': 5, 'cpu_mask': '0xFF00FF', 'poll': 10, 'n_gpu_layers': 98, 'repack': False, 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True, 'vk_disable_graph_optimize': True, 'vk_disable_mmvq': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.92 0.97 0.91
