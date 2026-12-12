# 20261202-202112_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_opentune-base_throughput

**OPENTUNE BASE: plain OpenTuner search over the default knob registry.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 25 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, n_gpu_layers, device, flash_attn, no_kv_offload, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_prefer_host_memory, vk_disable_host_visible_vidmem, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): none
- space file: none (default registry); seeds: defaults + 0
- system knobs tuned: no
- budget: test-limit none, stop-after 3600.0s, budget-s 1800s (tuning time)

## Baseline

- source: measured at the start of this run: mean of 5/5 default-config trials, 81.8 s, not in the tuning time (baseline.json)
- gen   71.41 tok/s | prompt    750.4 tok/s | TTFT  0.682 s |   14.0 ms/token | wall   15 s

## Progress

- evaluations executed: 41 ok, 33 failed/rejected, 30.1 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **1.006** (baseline = 1.000)
- changed vs default: {'threads': 26, 'n_gpu_layers': 96, 'cpu_disable_fusion': True, 'vk_force_mmvq': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 750.416 | 750.624 | +0.0% (better) |
| tg_tps (tok/s, higher is better) | 71.407 | 71.811 | +0.6% (better) |
| ttft_s (s, lower is better) | 0.682 | 0.682 | -0.0% (better) |
| tpot_ms (ms, lower is better) | 14.004 | 13.925 | -0.6% (better) |
| wall_s (s, lower is better) | 15.144 | 15.223 | +0.5% (worse) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 1.006 | 71.81 | 750.6 | 0.682 | 13.9 | 15 | {'threads': 26, 'n_gpu_layers': 96, 'cpu_disable_fusion': True, 'vk_force_mmvq': True} |
| 1.006 | 71.81 | 750.9 | 0.682 | 13.9 | 15 | {'threads': 26, 'cpu_mask': '0x5555', 'n_gpu_layers': 96, 'cpu_disable_fusion': True, 'vk_force_mmvq': True} |
| 1.005 | 71.79 | 750.7 | 0.682 | 13.9 | 15 | {'threads': 26, 'n_gpu_layers': 96, 'cpu_disable_fusion': True} |
| 1.003 | 71.65 | 750.3 | 0.682 | 14.0 | 15 | {'n_gpu_layers': 96, 'cpu_disable_fusion': True, 'vk_force_mmvq': True} |
| 1.003 | 71.64 | 750.0 | 0.683 | 14.0 | 15 | {'threads': 7, 'poll': 95, 'ubatch': 2048, 'n_gpu_layers': 96, 'cpu_disable_fusion': True, 'vk_force_mmvq': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 2.90 0.71 0.33
