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

- source: measured at the start of this run: mean of 5/5 default-config trials, 115.9 s, not in the tuning time (baseline.json)
- gen   37.57 tok/s | prompt   1481.5 tok/s | TTFT  0.346 s |   26.6 ms/token | wall   22 s

## Progress

- evaluations executed: 5 ok, 10 failed/rejected, 6.3 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **1.002** (baseline = 1.000)
- changed vs default: {'cpu_strict': True, 'flash_attn': 'on', 'cpu_tiled_mm': True, 'vk_disable_f16': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 1481.476 | 1532.620 | +3.5% (better) |
| tg_tps (tok/s, higher is better) | 37.572 | 37.644 | +0.2% (better) |
| ttft_s (s, lower is better) | 0.346 | 0.334 | -3.3% (better) |
| tpot_ms (ms, lower is better) | 26.616 | 26.565 | -0.2% (better) |
| wall_s (s, lower is better) | 21.812 | 21.688 | -0.6% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 1.002 | 37.64 | 1532.6 | 0.334 | 26.6 | 22 | {'cpu_strict': True, 'flash_attn': 'on', 'cpu_tiled_mm': True, 'vk_disable_f16': True} |
| 1.000 | 37.57 | 1479.9 | 0.346 | 26.6 | 22 | {'flash_attn': 'on'} |
| 1.000 | 37.55 | 1480.3 | 0.346 | 26.6 | 22 | {'cpu_strict': True, 'flash_attn': 'on', 'repack': False} |
| 0.999 | 37.53 | 1478.6 | 0.346 | 26.6 | 22 | defaults |
| 0.977 | 36.72 | 360.9 | 1.419 | 27.2 | 29 | {'no_op_offload': True, 'threads': 6, 'vk_disable_graph_optimize': True, 'vk_disable_mmvq': True, 'cpu_tiled_mm': True, 'load_mode': 'mmap', 'no_host': True, 'prio': '2', 'n_gpu_layers': 52, 'cpu_strict': True, 'ubatch': 64, 'poll': 18, 'vk_disable_async': True, 'cpu_disable_fusion': True, 'batch': 64, 'cpu_mask': '0xFFFFFFFF', 'vk_disable_f16': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 2.60 0.56 0.22
