# warmup

**OPENTUNE BASE: plain OpenTuner search over the default knob registry.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Qwen3.5-0.8B-Q8_0.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 25 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, n_gpu_layers, device, flash_attn, no_kv_offload, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_prefer_host_memory, vk_disable_host_visible_vidmem, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): none
- space file: none (default registry); seeds: defaults + 0
- system knobs tuned: no
- budget: test-limit none, stop-after 3600.0s, budget-s 180s (tuning time)

## Baseline

- source: measured at the start of this run: mean of 5/5 default-config trials, 44.5 s, not in the tuning time (baseline.json)
- gen   97.57 tok/s | prompt   5929.7 tok/s | TTFT  0.086 s |   10.2 ms/token | wall    8 s

## Progress

- evaluations executed: 4 ok, 3 failed/rejected, 3.0 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **0.995** (baseline = 1.000)
- changed vs default: nothing

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 5929.689 | 5932.516 | +0.0% (better) |
| tg_tps (tok/s, higher is better) | 97.574 | 97.051 | -0.5% (worse) |
| ttft_s (s, lower is better) | 0.086 | 0.086 | -0.0% (better) |
| tpot_ms (ms, lower is better) | 10.249 | 10.304 | +0.5% (worse) |
| wall_s (s, lower is better) | 8.341 | 8.407 | +0.8% (worse) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 0.995 | 97.05 | 5932.5 | 0.086 | 10.3 | 8 | defaults |
| 0.214 | 20.87 | 350.6 | 1.460 | 47.9 | 40 | {'vk_disable_host_visible_vidmem': True, 'vk_disable_mmvq': True, 'repack': False, 'threads': 12, 'cpu_disable_fusion': True, 'flash_attn': 'off', 'poll': 89, 'load_mode': 'none', 'vk_prefer_host_memory': True, 'ubatch': 64, 'prio': '2', 'vk_disable_async': True, 'no_host': True, 'n_gpu_layers': 8} |
| 0.153 | 14.97 | 288.7 | 1.773 | 66.8 | 55 | {'threads': 19, 'poll': 35, 'batch': 32, 'ubatch': 32, 'n_gpu_layers': 24, 'no_op_offload': True, 'no_host': True, 'cpu_tiled_mm': True, 'cpu_disable_fusion': True, 'vk_prefer_host_memory': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True, 'vk_disable_fusion': True, 'vk_disable_async': True, 'vk_force_mmvq': True} |
| 0.124 | 12.05 | 126.4 | 4.051 | 83.0 | 79 | {'ubatch': 64, 'load_mode': 'mlock', 'batch': 128, 'threads': 23, 'no_op_offload': True, 'cpu_tiled_mm': True, 'prio': '2', 'vk_disable_f16': True, 'no_kv_offload': True, 'vk_prefer_host_memory': True, 'cpu_mask': '0x5555', 'repack': False, 'n_gpu_layers': 5, 'poll': 36} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.16 0.13 0.11
