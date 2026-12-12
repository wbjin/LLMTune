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

- source: measured at the start of this run: mean of 5/5 default-config trials, 91.2 s, not in the tuning time (baseline.json)
- gen   69.11 tok/s | prompt    749.9 tok/s | TTFT  0.683 s |   14.5 ms/token | wall   17 s

## Progress

- evaluations executed: 20 ok, 17 failed/rejected, 12.7 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **1.038** (baseline = 1.000)
- changed vs default: {'threads': 29, 'poll': 30, 'batch': 128, 'ubatch': 32, 'n_gpu_layers': 42, 'no_op_offload': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 749.901 | 264.864 | -64.7% (worse) |
| tg_tps (tok/s, higher is better) | 69.112 | 71.768 | +3.8% (better) |
| ttft_s (s, lower is better) | 0.683 | 1.933 | +183.1% (worse) |
| tpot_ms (ms, lower is better) | 14.469 | 13.934 | -3.7% (better) |
| wall_s (s, lower is better) | 16.866 | 24.371 | +44.5% (worse) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 1.038 | 71.77 | 264.9 | 1.933 | 13.9 | 24 | {'threads': 29, 'poll': 30, 'batch': 128, 'ubatch': 32, 'n_gpu_layers': 42, 'no_op_offload': True} |
| 1.033 | 71.40 | 265.3 | 1.930 | 14.0 | 24 | {'threads': 5, 'poll': 30, 'batch': 128, 'ubatch': 32, 'n_gpu_layers': 93, 'no_op_offload': True} |
| 1.033 | 71.38 | 262.9 | 1.947 | 14.0 | 24 | {'threads': 29, 'poll': 30, 'batch': 32, 'ubatch': 32, 'n_gpu_layers': 42, 'no_op_offload': True} |
| 1.033 | 71.37 | 265.2 | 1.930 | 14.0 | 24 | {'threads': 3, 'poll': 30, 'batch': 128, 'ubatch': 32, 'n_gpu_layers': 42, 'no_op_offload': True} |
| 1.027 | 71.01 | 263.4 | 1.944 | 14.1 | 24 | {'threads': 29, 'poll': 30, 'batch': 128, 'ubatch': 32, 'n_gpu_layers': 42, 'no_op_offload': True, 'cpu_disable_fusion': True, 'vk_disable_async': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.03 0.11 0.11
