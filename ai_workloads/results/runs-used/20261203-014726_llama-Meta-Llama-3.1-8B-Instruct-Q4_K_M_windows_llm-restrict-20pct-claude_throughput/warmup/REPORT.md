# warmup

**OPENTUNE BASE: plain OpenTuner search over the default knob registry.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 25 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, n_gpu_layers, device, flash_attn, no_kv_offload, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_prefer_host_memory, vk_disable_host_visible_vidmem, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): none
- space file: none (default registry); seeds: defaults + 0
- system knobs tuned: no
- budget: test-limit none, stop-after 3600.0s, budget-s 360s (tuning time)

## Baseline

- source: measured at the start of this run: mean of 5/5 default-config trials, 83.5 s, not in the tuning time (baseline.json)
- gen   69.00 tok/s | prompt    749.8 tok/s | TTFT  0.683 s |   14.5 ms/token | wall   15 s

## Progress

- evaluations executed: 9 ok, 12 failed/rejected, 6.3 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **1.039** (baseline = 1.000)
- changed vs default: {'threads': 15, 'cpu_mask': '0xFFFFFFFF', 'poll': 18, 'batch': 128, 'ubatch': 64, 'n_gpu_layers': 33, 'flash_attn': 'off', 'no_host': True, 'repack': False, 'vk_disable_f16': True, 'vk_disable_async': True, 'vk_force_mmvq': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 749.772 | 308.129 | -58.9% (worse) |
| tg_tps (tok/s, higher is better) | 68.997 | 71.662 | +3.9% (better) |
| ttft_s (s, lower is better) | 0.683 | 1.662 | +143.3% (worse) |
| tpot_ms (ms, lower is better) | 14.493 | 13.954 | -3.7% (better) |
| wall_s (s, lower is better) | 15.468 | 20.535 | +32.8% (worse) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 1.039 | 71.66 | 308.1 | 1.662 | 14.0 | 21 | {'threads': 15, 'cpu_mask': '0xFFFFFFFF', 'poll': 18, 'batch': 128, 'ubatch': 64, 'n_gpu_layers': 33, 'flash_attn': 'off', 'no_host': True, 'repack': False, 'vk_disable_f16': True, 'vk_disable_async': True, 'vk_force_mmvq': True} |
| 1.018 | 70.22 | 367.6 | 1.393 | 14.2 | 18 | {'cpu_mask': '0x55555555', 'cpu_strict': True, 'poll': 88, 'batch': 128, 'ubatch': 32, 'n_gpu_layers': 87, 'no_host': True, 'repack': False, 'load_mode': 'none', 'cpu_disable_fusion': True, 'vk_disable_graph_optimize': True, 'vk_disable_async': True} |
| 1.018 | 70.21 | 367.5 | 1.393 | 14.2 | 18 | {'threads': 6, 'cpu_mask': '0x55555555', 'cpu_strict': True, 'poll': 88, 'batch': 128, 'ubatch': 32, 'n_gpu_layers': 87, 'no_host': True, 'repack': False, 'load_mode': 'none', 'cpu_tiled_mm': True, 'cpu_disable_fusion': True, 'vk_disable_graph_optimize': True, 'vk_disable_async': True} |
| 1.017 | 70.19 | 367.3 | 1.394 | 14.2 | 18 | {'cpu_mask': '0xFFFFFFFF', 'cpu_strict': True, 'poll': 88, 'batch': 128, 'ubatch': 32, 'n_gpu_layers': 72, 'repack': False, 'load_mode': 'none', 'cpu_disable_fusion': True, 'vk_disable_graph_optimize': True, 'vk_disable_async': True} |
| 1.000 | 69.00 | 750.0 | 0.683 | 14.5 | 15 | defaults |

## Run conditions (at start)

- load average before (1/5/15 min): 0.17 0.13 0.10
