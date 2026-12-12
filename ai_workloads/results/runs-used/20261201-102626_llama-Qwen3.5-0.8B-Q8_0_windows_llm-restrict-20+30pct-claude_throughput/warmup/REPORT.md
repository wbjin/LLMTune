# warmup

**OPENTUNE BASE: plain OpenTuner search over the default knob registry.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Qwen3.5-0.8B-Q8_0.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 25 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, n_gpu_layers, device, flash_attn, no_kv_offload, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_prefer_host_memory, vk_disable_host_visible_vidmem, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): none
- space file: none (default registry); seeds: defaults + 0
- system knobs tuned: no
- budget: test-limit none, stop-after 3600.0s, budget-s 360s (tuning time)

## Baseline

- source: measured at the start of this run: mean of 5/5 default-config trials, 45.4 s, not in the tuning time (baseline.json)
- gen   95.93 tok/s | prompt   6217.5 tok/s | TTFT  0.082 s |   10.4 ms/token | wall    9 s

## Progress

- evaluations executed: 21 ok, 12 failed/rejected, 6.4 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **1.957** (baseline = 1.000)
- changed vs default: {'load_mode': 'mmap', 'cpu_mask': '0xFFFF', 'batch': 4096, 'vk_force_mmvq': True, 'cpu_disable_fusion': True, 'no_op_offload': True, 'n_gpu_layers': 97, 'flash_attn': 'off', 'vk_disable_fusion': True, 'vk_disable_host_visible_vidmem': True, 'ubatch': 32, 'poll': 94, 'threads': 21, 'repack': False}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 6217.546 | 1731.007 | -72.2% (worse) |
| tg_tps (tok/s, higher is better) | 95.929 | 187.747 | +95.7% (better) |
| ttft_s (s, lower is better) | 0.082 | 0.296 | +259.2% (worse) |
| tpot_ms (ms, lower is better) | 10.424 | 5.326 | -48.9% (better) |
| wall_s (s, lower is better) | 8.509 | 6.424 | -24.5% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 1.957 | 187.75 | 1731.0 | 0.296 | 5.3 | 6 | {'load_mode': 'mmap', 'cpu_mask': '0xFFFF', 'batch': 4096, 'vk_force_mmvq': True, 'cpu_disable_fusion': True, 'no_op_offload': True, 'n_gpu_layers': 97, 'flash_attn': 'off', 'vk_disable_fusion': True, 'vk_disable_host_visible_vidmem': True, 'ubatch': 32, 'poll': 94, 'threads': 21, 'repack': False} |
| 1.950 | 187.11 | 1726.5 | 0.297 | 5.3 | 6 | {'load_mode': 'mmap', 'cpu_mask': '0xFFFF', 'batch': 4096, 'vk_force_mmvq': True, 'cpu_disable_fusion': True, 'no_op_offload': True, 'n_gpu_layers': 97, 'flash_attn': 'off', 'vk_disable_fusion': True, 'vk_disable_host_visible_vidmem': True, 'ubatch': 32, 'cpu_tiled_mm': True, 'poll': 94, 'threads': 21, 'repack': False} |
| 1.950 | 187.11 | 1742.2 | 0.294 | 5.3 | 7 | {'load_mode': 'mmap', 'cpu_mask': '0xFFFF', 'batch': 4096, 'vk_force_mmvq': True, 'cpu_disable_fusion': True, 'n_gpu_layers': 97, 'vk_disable_f16': True, 'flash_attn': 'off', 'vk_disable_fusion': True, 'vk_disable_host_visible_vidmem': True, 'ubatch': 32, 'poll': 94, 'threads': 21, 'repack': False} |
| 1.944 | 186.47 | 1656.6 | 0.309 | 5.4 | 7 | {'load_mode': 'mmap', 'cpu_mask': '0xFFFF', 'batch': 4096, 'vk_force_mmvq': True, 'cpu_disable_fusion': True, 'no_op_offload': True, 'n_gpu_layers': 97, 'vk_disable_fusion': True, 'vk_disable_host_visible_vidmem': True, 'ubatch': 32, 'poll': 34, 'threads': 21, 'repack': False} |
| 1.931 | 185.24 | 1681.7 | 0.304 | 5.4 | 7 | {'load_mode': 'mmap', 'cpu_mask': '0xFFFF', 'batch': 4096, 'vk_force_mmvq': True, 'cpu_disable_fusion': True, 'vk_disable_async': True, 'no_op_offload': True, 'n_gpu_layers': 97, 'flash_attn': 'off', 'vk_disable_fusion': True, 'vk_disable_host_visible_vidmem': True, 'ubatch': 32, 'poll': 94, 'threads': 21, 'repack': False} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.24 0.14 0.10
