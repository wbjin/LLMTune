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

- source: measured at the start of this run: mean of 5/5 default-config trials, 45.2 s, not in the tuning time (baseline.json)
- gen   96.13 tok/s | prompt   5884.6 tok/s | TTFT  0.087 s |   10.4 ms/token | wall    8 s

## Progress

- evaluations executed: 15 ok, 10 failed/rejected, 6.7 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **1.004** (baseline = 1.000)
- changed vs default: nothing

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 5884.574 | 5888.230 | +0.1% (better) |
| tg_tps (tok/s, higher is better) | 96.128 | 96.470 | +0.4% (better) |
| ttft_s (s, lower is better) | 0.087 | 0.087 | -0.1% (better) |
| tpot_ms (ms, lower is better) | 10.403 | 10.366 | -0.4% (better) |
| wall_s (s, lower is better) | 8.488 | 8.401 | -1.0% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 1.004 | 96.47 | 5888.2 | 0.087 | 10.4 | 8 | defaults |
| 1.002 | 96.36 | 5886.4 | 0.087 | 10.4 | 8 | {'cpu_strict': True, 'batch': 512} |
| 0.999 | 96.02 | 997.3 | 0.513 | 10.4 | 11 | {'ubatch': 64, 'no_host': True} |
| 0.988 | 95.00 | 5851.1 | 0.088 | 10.5 | 9 | {'vk_disable_async': True} |
| 0.978 | 94.02 | 5784.7 | 0.089 | 10.6 | 9 | {'cpu_mask': '0x55555555', 'n_gpu_layers': 85, 'vk_disable_graph_optimize': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.10 0.17 0.18
