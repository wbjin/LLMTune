# warmup

**OPENTUNE BASE: plain OpenTuner search over the default knob registry.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Qwen3.5-4B-Q4_K_M.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 25 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, n_gpu_layers, device, flash_attn, no_kv_offload, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_prefer_host_memory, vk_disable_host_visible_vidmem, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): none
- space file: none (default registry); seeds: defaults + 0
- system knobs tuned: no
- budget: test-limit none, stop-after 3600.0s, budget-s 900s (tuning time)

## Baseline

- source: measured at the start of this run: mean of 5/5 default-config trials, 120.0 s, not in the tuning time (baseline.json)
- gen   36.46 tok/s | prompt   1453.8 tok/s | TTFT  0.352 s |   27.4 ms/token | wall   23 s

## Progress

- evaluations executed: 18 ok, 14 failed/rejected, 16.0 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **2.191** (baseline = 1.000)
- changed vs default: {'threads': 25, 'poll': 24, 'vk_disable_host_visible_vidmem': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 1453.789 | 1456.231 | +0.2% (better) |
| tg_tps (tok/s, higher is better) | 36.458 | 79.885 | +119.1% (better) |
| ttft_s (s, lower is better) | 0.352 | 0.352 | -0.2% (better) |
| tpot_ms (ms, lower is better) | 27.429 | 12.518 | -54.4% (better) |
| wall_s (s, lower is better) | 22.530 | 12.912 | -42.7% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 2.191 | 79.88 | 1456.2 | 0.352 | 12.5 | 13 | {'threads': 25, 'poll': 24, 'vk_disable_host_visible_vidmem': True} |
| 2.190 | 79.83 | 1457.2 | 0.351 | 12.5 | 13 | {'threads': 25, 'poll': 24, 'load_mode': 'mmap', 'vk_disable_host_visible_vidmem': True} |
| 2.189 | 79.80 | 1346.2 | 0.380 | 12.5 | 13 | {'threads': 25, 'poll': 24, 'ubatch': 256, 'n_gpu_layers': 43, 'vk_disable_host_visible_vidmem': True, 'vk_disable_mmvq': True} |
| 2.183 | 79.58 | 1457.7 | 0.351 | 12.6 | 13 | {'threads': 25, 'cpu_mask': '0xFFFFFFFF', 'poll': 24, 'vk_disable_host_visible_vidmem': True, 'vk_disable_async': True} |
| 2.176 | 79.34 | 590.4 | 0.867 | 12.6 | 16 | {'threads': 25, 'cpu_mask': '0x5555', 'cpu_strict': True, 'poll': 24, 'ubatch': 32, 'load_mode': 'mmap+mlock', 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.17 0.13 0.10
