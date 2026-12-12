# 20261201-021843_llama-Qwen3.5-0.8B-Q8_0_windows_opentune-base_throughput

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
- gen   97.92 tok/s | prompt   6291.6 tok/s | TTFT  0.081 s |   10.2 ms/token | wall    8 s

## Progress

- evaluations executed: 90 ok, 28 failed/rejected, 30.3 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **2.098** (baseline = 1.000)
- changed vs default: {'threads': 23, 'cpu_mask': '0xFFFF', 'poll': 14, 'prio': '1', 'batch': 4096, 'ubatch': 1024, 'n_gpu_layers': 98, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'repack': False, 'load_mode': 'mmap', 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_graph_optimize': True, 'vk_disable_mmvq': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 6291.591 | 6441.214 | +2.4% (better) |
| tg_tps (tok/s, higher is better) | 97.921 | 205.407 | +109.8% (better) |
| ttft_s (s, lower is better) | 0.081 | 0.079 | -2.3% (better) |
| tpot_ms (ms, lower is better) | 10.212 | 4.868 | -52.3% (better) |
| wall_s (s, lower is better) | 8.339 | 4.903 | -41.2% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 2.098 | 205.41 | 6441.2 | 0.079 | 4.9 | 5 | {'threads': 23, 'cpu_mask': '0xFFFF', 'poll': 14, 'prio': '1', 'batch': 4096, 'ubatch': 1024, 'n_gpu_layers': 98, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'repack': False, 'load_mode': 'mmap', 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_graph_optimize': True, 'vk_disable_mmvq': True} |
| 2.094 | 205.02 | 6440.4 | 0.079 | 4.9 | 5 | {'threads': 9, 'cpu_mask': '0xFFFF', 'poll': 14, 'prio': '1', 'batch': 4096, 'ubatch': 1024, 'n_gpu_layers': 98, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'repack': False, 'load_mode': 'mmap', 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_graph_optimize': True, 'vk_disable_mmvq': True} |
| 2.091 | 204.79 | 6394.4 | 0.080 | 4.9 | 5 | {'cpu_mask': '0xFFFF', 'poll': 38, 'prio': '1', 'batch': 4096, 'ubatch': 1024, 'n_gpu_layers': 87, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'repack': False, 'load_mode': 'mmap', 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_graph_optimize': True, 'vk_disable_mmvq': True} |
| 2.090 | 204.66 | 6409.9 | 0.080 | 4.9 | 5 | {'threads': 20, 'poll': 10, 'prio': '1', 'batch': 4096, 'ubatch': 1024, 'n_gpu_layers': 98, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'repack': False, 'load_mode': 'mmap+mlock', 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_graph_optimize': True} |
| 2.089 | 204.55 | 6428.0 | 0.080 | 4.9 | 5 | {'threads': 21, 'cpu_mask': '0xFFFF', 'poll': 12, 'prio': '1', 'batch': 4096, 'ubatch': 1024, 'n_gpu_layers': 98, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'repack': False, 'load_mode': 'mmap+mlock', 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_graph_optimize': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.10 0.10 0.09
