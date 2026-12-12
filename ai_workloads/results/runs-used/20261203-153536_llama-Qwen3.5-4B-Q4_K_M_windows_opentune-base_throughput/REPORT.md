# 20261203-153536_llama-Qwen3.5-4B-Q4_K_M_windows_opentune-base_throughput

**OPENTUNE BASE: plain OpenTuner search over the default knob registry.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Qwen3.5-4B-Q4_K_M.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 25 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, n_gpu_layers, device, flash_attn, no_kv_offload, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_prefer_host_memory, vk_disable_host_visible_vidmem, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): none
- space file: none (default registry); seeds: defaults + 0
- system knobs tuned: no
- budget: test-limit none, stop-after 3600.0s, budget-s 1800s (tuning time)

## Baseline

- source: measured at the start of this run: mean of 5/5 default-config trials, 106.4 s, not in the tuning time (baseline.json)
- gen   37.54 tok/s | prompt   1478.7 tok/s | TTFT  0.346 s |   26.6 ms/token | wall   20 s

## Progress

- evaluations executed: 27 ok, 35 failed/rejected, 30.1 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **2.167** (baseline = 1.000)
- changed vs default: {'threads': 15, 'cpu_strict': True, 'prio': '1', 'batch': 4096, 'n_gpu_layers': 86, 'flash_attn': 'off', 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True, 'vk_force_mmvq': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 1478.664 | 1560.076 | +5.5% (better) |
| tg_tps (tok/s, higher is better) | 37.542 | 81.346 | +116.7% (better) |
| ttft_s (s, lower is better) | 0.346 | 0.328 | -5.2% (better) |
| tpot_ms (ms, lower is better) | 26.637 | 12.293 | -53.8% (better) |
| wall_s (s, lower is better) | 20.018 | 11.674 | -41.7% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 2.167 | 81.35 | 1560.1 | 0.328 | 12.3 | 12 | {'threads': 15, 'cpu_strict': True, 'prio': '1', 'batch': 4096, 'n_gpu_layers': 86, 'flash_attn': 'off', 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True, 'vk_force_mmvq': True} |
| 2.156 | 80.94 | 1529.6 | 0.335 | 12.4 | 12 | {'threads': 15, 'cpu_strict': True, 'batch': 4096, 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True, 'vk_force_mmvq': True} |
| 2.155 | 80.90 | 1471.5 | 0.348 | 12.4 | 12 | {'threads': 15, 'repack': False, 'vk_disable_host_visible_vidmem': True, 'vk_disable_graph_optimize': True, 'vk_disable_mmvq': True} |
| 2.139 | 80.29 | 1522.6 | 0.336 | 12.5 | 11 | {'n_gpu_layers': 75, 'no_op_offload': True, 'no_host': True, 'load_mode': 'dio', 'cpu_tiled_mm': True, 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True, 'vk_disable_graph_optimize': True} |
| 2.092 | 78.56 | 1483.9 | 0.345 | 12.7 | 12 | {'threads': 15, 'cpu_mask': '0x5555', 'poll': 57, 'flash_attn': 'off', 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_fusion': True, 'vk_force_mmvq': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.07 0.11 0.14
