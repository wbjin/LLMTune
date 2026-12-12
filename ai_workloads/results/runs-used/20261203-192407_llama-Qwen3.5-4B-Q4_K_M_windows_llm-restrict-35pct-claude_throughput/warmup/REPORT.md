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

- source: measured at the start of this run: mean of 5/5 default-config trials, 115.9 s, not in the tuning time (baseline.json)
- gen   37.52 tok/s | prompt   1479.3 tok/s | TTFT  0.346 s |   26.7 ms/token | wall   22 s

## Progress

- evaluations executed: 8 ok, 10 failed/rejected, 10.7 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **1.003** (baseline = 1.000)
- changed vs default: nothing

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 1479.258 | 1478.752 | -0.0% (worse) |
| tg_tps (tok/s, higher is better) | 37.517 | 37.620 | +0.3% (better) |
| ttft_s (s, lower is better) | 0.346 | 0.346 | +0.0% (worse) |
| tpot_ms (ms, lower is better) | 26.654 | 26.581 | -0.3% (better) |
| wall_s (s, lower is better) | 21.827 | 21.785 | -0.2% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 1.003 | 37.62 | 1478.8 | 0.346 | 26.6 | 22 | defaults |
| 1.003 | 37.62 | 1482.5 | 0.345 | 26.6 | 22 | {'cpu_mask': '0x55555555'} |
| 1.002 | 37.60 | 1481.5 | 0.346 | 26.6 | 22 | {'flash_attn': 'on'} |
| 0.999 | 37.48 | 1481.8 | 0.346 | 26.7 | 22 | {'poll': 89} |
| 0.998 | 37.43 | 1481.7 | 0.346 | 26.7 | 22 | {'cpu_disable_fusion': True, 'vk_force_mmvq': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.16 0.15 0.16
