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
- gen   97.79 tok/s | prompt   5962.7 tok/s | TTFT  0.086 s |   10.2 ms/token | wall    8 s

## Progress

- evaluations executed: 13 ok, 12 failed/rejected, 6.1 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **1.003** (baseline = 1.000)
- changed vs default: nothing

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 5962.699 | 5947.240 | -0.3% (worse) |
| tg_tps (tok/s, higher is better) | 97.785 | 98.127 | +0.3% (better) |
| ttft_s (s, lower is better) | 0.086 | 0.086 | +0.3% (worse) |
| tpot_ms (ms, lower is better) | 10.227 | 10.191 | -0.3% (better) |
| wall_s (s, lower is better) | 8.357 | 8.344 | -0.2% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 1.003 | 98.13 | 5947.2 | 0.086 | 10.2 | 8 | defaults |
| 0.998 | 97.61 | 5949.3 | 0.086 | 10.2 | 8 | {'prio': '2'} |
| 0.996 | 97.40 | 5952.5 | 0.086 | 10.3 | 8 | {'n_gpu_layers': 55} |
| 0.956 | 93.48 | 6028.6 | 0.085 | 10.7 | 9 | {'threads': 20, 'cpu_mask': '0xFFFFFFFF', 'batch': 1024, 'n_gpu_layers': 97, 'flash_attn': 'off', 'vk_disable_graph_optimize': True, 'vk_force_mmvq': True} |
| 0.937 | 91.67 | 5762.9 | 0.089 | 10.9 | 9 | {'cpu_strict': True, 'vk_disable_fusion': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.14 0.16 0.10
