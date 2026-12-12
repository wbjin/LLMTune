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

- source: measured at the start of this run: mean of 5/5 default-config trials, 83.4 s, not in the tuning time (baseline.json)
- gen   68.97 tok/s | prompt    750.8 tok/s | TTFT  0.682 s |   14.5 ms/token | wall   15 s

## Progress

- evaluations executed: 8 ok, 9 failed/rejected, 6.6 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **1.002** (baseline = 1.000)
- changed vs default: {'threads': 15, 'cpu_strict': True, 'batch': 4096, 'ubatch': 256, 'n_gpu_layers': 90, 'no_host': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 750.788 | 429.291 | -42.8% (worse) |
| tg_tps (tok/s, higher is better) | 68.966 | 69.110 | +0.2% (better) |
| ttft_s (s, lower is better) | 0.682 | 1.193 | +74.9% (worse) |
| tpot_ms (ms, lower is better) | 14.500 | 14.470 | -0.2% (better) |
| wall_s (s, lower is better) | 15.437 | 18.703 | +21.2% (worse) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 1.002 | 69.11 | 429.3 | 1.193 | 14.5 | 19 | {'threads': 15, 'cpu_strict': True, 'batch': 4096, 'ubatch': 256, 'n_gpu_layers': 90, 'no_host': True} |
| 1.000 | 68.98 | 750.5 | 0.682 | 14.5 | 15 | defaults |
| 1.000 | 68.93 | 749.9 | 0.683 | 14.5 | 15 | {'vk_force_mmvq': True} |
| 0.976 | 67.33 | 865.3 | 0.592 | 14.9 | 15 | {'prio': '1', 'n_gpu_layers': 88, 'flash_attn': 'off', 'no_op_offload': True, 'vk_force_mmvq': True} |
| 0.946 | 65.22 | 748.1 | 0.684 | 15.3 | 17 | {'load_mode': 'mmap+mlock', 'vk_disable_fusion': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.07 0.11 0.09
