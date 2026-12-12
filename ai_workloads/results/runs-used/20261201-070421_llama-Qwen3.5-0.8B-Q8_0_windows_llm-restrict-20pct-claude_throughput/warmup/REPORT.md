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

- source: measured at the start of this run: mean of 5/5 default-config trials, 44.5 s, not in the tuning time (baseline.json)
- gen   97.92 tok/s | prompt   6282.5 tok/s | TTFT  0.081 s |   10.2 ms/token | wall    8 s

## Progress

- evaluations executed: 11 ok, 5 failed/rejected, 6.1 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **0.999** (baseline = 1.000)
- changed vs default: {'no_op_offload': True, 'vk_disable_mmvq': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 6282.526 | 6289.796 | +0.1% (better) |
| tg_tps (tok/s, higher is better) | 97.919 | 97.778 | -0.1% (worse) |
| ttft_s (s, lower is better) | 0.081 | 0.081 | -0.1% (better) |
| tpot_ms (ms, lower is better) | 10.213 | 10.227 | +0.1% (worse) |
| wall_s (s, lower is better) | 8.351 | 8.243 | -1.3% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 0.999 | 97.78 | 6289.8 | 0.081 | 10.2 | 8 | {'no_op_offload': True, 'vk_disable_mmvq': True} |
| 0.998 | 97.72 | 6572.2 | 0.078 | 10.2 | 8 | {'cpu_mask': '0xFFFF', 'flash_attn': 'off', 'no_host': True, 'vk_disable_f16': True} |
| 0.997 | 97.64 | 6277.1 | 0.082 | 10.2 | 8 | defaults |
| 0.924 | 90.50 | 6067.2 | 0.084 | 11.1 | 9 | {'prio': '2', 'n_gpu_layers': 98, 'no_op_offload': True, 'repack': False, 'cpu_tiled_mm': True, 'vk_disable_fusion': True, 'vk_force_mmvq': True} |
| 0.338 | 33.06 | 322.0 | 1.590 | 30.2 | 30 | {'cpu_strict': True, 'vk_disable_graph_optimize': True, 'threads': 23, 'vk_disable_async': True, 'poll': 17, 'flash_attn': 'on', 'load_mode': 'none', 'ubatch': 64, 'n_gpu_layers': 5, 'cpu_mask': '0x5555', 'batch': 1024} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.14 0.10 0.09
