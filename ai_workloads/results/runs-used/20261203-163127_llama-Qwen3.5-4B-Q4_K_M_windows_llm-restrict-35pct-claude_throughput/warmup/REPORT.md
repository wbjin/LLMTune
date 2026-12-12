# warmup

**OPENTUNE BASE: plain OpenTuner search over the default knob registry.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Qwen3.5-4B-Q4_K_M.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 25 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, n_gpu_layers, device, flash_attn, no_kv_offload, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_prefer_host_memory, vk_disable_host_visible_vidmem, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): none
- space file: none (default registry); seeds: defaults + 0
- system knobs tuned: no
- budget: test-limit none, stop-after 3600.0s, budget-s 630s (tuning time)

## Baseline

- source: measured at the start of this run: mean of 5/5 default-config trials, 117.2 s, not in the tuning time (baseline.json)
- gen   37.35 tok/s | prompt   1480.3 tok/s | TTFT  0.346 s |   26.8 ms/token | wall   22 s

## Progress

- evaluations executed: 16 ok, 10 failed/rejected, 11.1 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **2.200** (baseline = 1.000)
- changed vs default: {'poll': 92, 'ubatch': 32, 'no_op_offload': True, 'repack': False, 'load_mode': 'mmap+mlock', 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_mmvq': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 1480.344 | 600.651 | -59.4% (worse) |
| tg_tps (tok/s, higher is better) | 37.350 | 82.162 | +120.0% (better) |
| ttft_s (s, lower is better) | 0.346 | 0.852 | +146.5% (worse) |
| tpot_ms (ms, lower is better) | 26.774 | 12.171 | -54.5% (better) |
| wall_s (s, lower is better) | 22.041 | 15.662 | -28.9% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 2.200 | 82.16 | 600.7 | 0.852 | 12.2 | 16 | {'poll': 92, 'ubatch': 32, 'no_op_offload': True, 'repack': False, 'load_mode': 'mmap+mlock', 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_mmvq': True} |
| 2.154 | 80.45 | 594.7 | 0.861 | 12.4 | 16 | {'poll': 92, 'ubatch': 32, 'repack': False, 'load_mode': 'mmap+mlock', 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_graph_optimize': True} |
| 2.118 | 79.12 | 591.0 | 0.866 | 12.6 | 16 | {'ubatch': 32, 'no_op_offload': True, 'repack': False, 'load_mode': 'mmap+mlock', 'cpu_tiled_mm': True, 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_fusion': True, 'vk_disable_mmvq': True} |
| 2.118 | 79.09 | 591.9 | 0.865 | 12.6 | 15 | {'ubatch': 32, 'no_op_offload': True, 'repack': False, 'load_mode': 'mlock', 'cpu_tiled_mm': True, 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_fusion': True, 'vk_disable_mmvq': True} |
| 2.104 | 78.58 | 591.4 | 0.866 | 12.7 | 16 | {'cpu_strict': True, 'ubatch': 32, 'no_op_offload': True, 'repack': False, 'load_mode': 'mmap+mlock', 'cpu_tiled_mm': True, 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_fusion': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.01 0.03 0.07
