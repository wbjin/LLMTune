# warmup

**OPENTUNE BASE: plain OpenTuner search over the default knob registry.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Qwen3.5-4B-Q4_K_M.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 25 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, n_gpu_layers, device, flash_attn, no_kv_offload, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_prefer_host_memory, vk_disable_host_visible_vidmem, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): none
- space file: none (default registry); seeds: defaults + 0
- system knobs tuned: no
- budget: test-limit none, stop-after 3600.0s, budget-s 180s (tuning time)

## Baseline

- source: measured at the start of this run: mean of 5/5 default-config trials, 116.9 s, not in the tuning time (baseline.json)
- gen   37.49 tok/s | prompt   1480.4 tok/s | TTFT  0.346 s |   26.7 ms/token | wall   22 s

## Progress

- evaluations executed: 4 ok, 4 failed/rejected, 3.4 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **1.001** (baseline = 1.000)
- changed vs default: {'vk_disable_f16': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 1480.365 | 1533.181 | +3.6% (better) |
| tg_tps (tok/s, higher is better) | 37.490 | 37.525 | +0.1% (better) |
| ttft_s (s, lower is better) | 0.346 | 0.334 | -3.4% (better) |
| tpot_ms (ms, lower is better) | 26.674 | 26.649 | -0.1% (better) |
| wall_s (s, lower is better) | 22.005 | 21.749 | -1.2% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 1.001 | 37.52 | 1533.2 | 0.334 | 26.6 | 22 | {'vk_disable_f16': True} |
| 0.998 | 37.43 | 1481.9 | 0.346 | 26.7 | 22 | defaults |
| 0.507 | 19.02 | 1190.1 | 0.430 | 52.6 | 39 | {'poll': 62, 'n_gpu_layers': 89, 'flash_attn': 'on', 'no_kv_offload': True, 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_fusion': True, 'vk_disable_graph_optimize': True, 'vk_disable_mmvq': True} |
| 0.378 | 14.16 | 431.0 | 1.188 | 70.6 | 54 | {'threads': 30, 'cpu_mask': '0x5555', 'poll': 85, 'prio': '1', 'batch': 64, 'ubatch': 64, 'n_gpu_layers': 74, 'no_kv_offload': True, 'no_host': True, 'repack': False, 'load_mode': 'none', 'vk_disable_host_visible_vidmem': True, 'vk_disable_async': True, 'vk_force_mmvq': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.14 0.10 0.09
