# warmup

**OPENTUNE BASE: plain OpenTuner search over the default knob registry.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 25 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, n_gpu_layers, device, flash_attn, no_kv_offload, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_prefer_host_memory, vk_disable_host_visible_vidmem, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): none
- space file: none (default registry); seeds: defaults + 0
- system knobs tuned: no
- budget: test-limit none, stop-after 7200.0s, budget-s 720s (tuning time)

## Baseline

- source: measured at the start of this run: mean of 5/5 default-config trials, 91.0 s, not in the tuning time (baseline.json)
- gen   69.08 tok/s | prompt    749.7 tok/s | TTFT  0.683 s |   14.5 ms/token | wall   17 s

## Progress

- evaluations executed: 9 ok, 16 failed/rejected, 12.4 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **1.004** (baseline = 1.000)
- changed vs default: {'threads': 9, 'cpu_mask': '0x55555555', 'poll': 65, 'prio': '1', 'batch': 256, 'ubatch': 64, 'n_gpu_layers': 57, 'flash_attn': 'off', 'no_op_offload': True, 'load_mode': 'dio', 'cpu_disable_fusion': True, 'vk_disable_fusion': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 749.717 | 288.003 | -61.6% (worse) |
| tg_tps (tok/s, higher is better) | 69.078 | 69.321 | +0.4% (better) |
| ttft_s (s, lower is better) | 0.683 | 1.778 | +160.3% (worse) |
| tpot_ms (ms, lower is better) | 14.476 | 14.426 | -0.4% (better) |
| wall_s (s, lower is better) | 16.867 | 21.686 | +28.6% (worse) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 1.004 | 69.32 | 288.0 | 1.778 | 14.4 | 22 | {'threads': 9, 'cpu_mask': '0x55555555', 'poll': 65, 'prio': '1', 'batch': 256, 'ubatch': 64, 'n_gpu_layers': 57, 'flash_attn': 'off', 'no_op_offload': True, 'load_mode': 'dio', 'cpu_disable_fusion': True, 'vk_disable_fusion': True} |
| 1.003 | 69.29 | 286.2 | 1.789 | 14.4 | 22 | {'threads': 9, 'cpu_mask': '0x55555555', 'poll': 65, 'prio': '2', 'batch': 256, 'ubatch': 64, 'n_gpu_layers': 57, 'flash_attn': 'off', 'no_op_offload': True, 'load_mode': 'dio', 'cpu_disable_fusion': True, 'vk_disable_fusion': True} |
| 1.001 | 69.16 | 310.8 | 1.648 | 14.5 | 21 | {'threads': 9, 'cpu_mask': '0x55555555', 'poll': 65, 'prio': '1', 'batch': 256, 'ubatch': 64, 'n_gpu_layers': 57, 'flash_attn': 'on', 'load_mode': 'dio', 'cpu_disable_fusion': True, 'vk_disable_fusion': True, 'vk_force_mmvq': True} |
| 0.999 | 69.04 | 750.1 | 0.683 | 14.5 | 17 | defaults |
| 0.521 | 35.99 | 441.8 | 1.159 | 27.8 | 27 | {'threads': 9, 'cpu_mask': '0x55555555', 'poll': 65, 'prio': '1', 'batch': 256, 'ubatch': 64, 'n_gpu_layers': 57, 'flash_attn': 'on', 'no_kv_offload': True, 'no_op_offload': True, 'load_mode': 'dio', 'cpu_disable_fusion': True, 'vk_disable_fusion': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.35 0.17 0.12
