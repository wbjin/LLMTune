# warmup

**OPENTUNE BASE: plain OpenTuner search over the default knob registry.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 25 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, n_gpu_layers, device, flash_attn, no_kv_offload, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_prefer_host_memory, vk_disable_host_visible_vidmem, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): none
- space file: none (default registry); seeds: defaults + 0
- system knobs tuned: no
- budget: test-limit none, stop-after 3600.0s, budget-s 900s (tuning time)

## Baseline

- source: measured at the start of this run: mean of 5/5 default-config trials, 83.5 s, not in the tuning time (baseline.json)
- gen   68.99 tok/s | prompt    749.9 tok/s | TTFT  0.683 s |   14.5 ms/token | wall   15 s

## Progress

- evaluations executed: 22 ok, 19 failed/rejected, 15.3 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **1.002** (baseline = 1.000)
- changed vs default: {'cpu_mask': '0xFFFF', 'ubatch': 128}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 749.947 | 387.015 | -48.4% (worse) |
| tg_tps (tok/s, higher is better) | 68.987 | 69.122 | +0.2% (better) |
| ttft_s (s, lower is better) | 0.683 | 1.323 | +93.8% (worse) |
| tpot_ms (ms, lower is better) | 14.496 | 14.467 | -0.2% (better) |
| wall_s (s, lower is better) | 15.461 | 19.200 | +24.2% (worse) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 1.002 | 69.12 | 387.0 | 1.323 | 14.5 | 19 | {'cpu_mask': '0xFFFF', 'ubatch': 128} |
| 1.002 | 69.12 | 387.5 | 1.321 | 14.5 | 19 | {'threads': 13, 'cpu_mask': '0xFFFF', 'ubatch': 128, 'cpu_tiled_mm': True} |
| 1.001 | 69.08 | 386.0 | 1.327 | 14.5 | 19 | {'cpu_mask': '0xFFFF', 'cpu_strict': True, 'poll': 42, 'ubatch': 128} |
| 1.001 | 69.07 | 387.9 | 1.320 | 14.5 | 19 | {'cpu_mask': '0xFFFF', 'poll': 19, 'ubatch': 128, 'repack': False} |
| 1.001 | 69.05 | 387.3 | 1.322 | 14.5 | 19 | {'cpu_mask': '0xFFFF', 'poll': 8, 'ubatch': 128, 'cpu_disable_fusion': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.08 0.09 0.14
