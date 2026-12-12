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

- source: measured at the start of this run: mean of 5/5 default-config trials, 45.6 s, not in the tuning time (baseline.json)
- gen   96.39 tok/s | prompt   6221.9 tok/s | TTFT  0.082 s |   10.4 ms/token | wall    9 s

## Progress

- evaluations executed: 6 ok, 4 failed/rejected, 3.2 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **0.996** (baseline = 1.000)
- changed vs default: nothing

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 6221.913 | 6223.090 | +0.0% (better) |
| tg_tps (tok/s, higher is better) | 96.387 | 96.002 | -0.4% (worse) |
| ttft_s (s, lower is better) | 0.082 | 0.082 | -0.0% (better) |
| tpot_ms (ms, lower is better) | 10.375 | 10.416 | +0.4% (worse) |
| wall_s (s, lower is better) | 8.553 | 8.500 | -0.6% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 0.996 | 96.00 | 6223.1 | 0.082 | 10.4 | 8 | defaults |
| 0.992 | 95.62 | 6215.9 | 0.082 | 10.5 | 9 | {'poll': 94} |
| 0.976 | 94.07 | 6219.7 | 0.082 | 10.6 | 9 | {'prio': '1', 'flash_attn': 'on', 'vk_force_mmvq': True} |
| 0.152 | 14.70 | 983.8 | 0.520 | 68.0 | 48 | {'repack': False, 'vk_prefer_host_memory': True, 'vk_disable_graph_optimize': True, 'vk_disable_async': True} |
| 0.151 | 14.55 | 991.5 | 0.516 | 68.7 | 49 | {'poll': 40, 'no_op_offload': True, 'no_host': True, 'cpu_tiled_mm': True, 'vk_prefer_host_memory': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.13 0.11 0.09
