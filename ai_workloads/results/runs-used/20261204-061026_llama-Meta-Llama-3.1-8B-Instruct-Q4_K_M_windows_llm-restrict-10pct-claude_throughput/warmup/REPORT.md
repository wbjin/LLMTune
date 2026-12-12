# warmup

**OPENTUNE BASE: plain OpenTuner search over the default knob registry.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 25 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, n_gpu_layers, device, flash_attn, no_kv_offload, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_prefer_host_memory, vk_disable_host_visible_vidmem, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): none
- space file: none (default registry); seeds: defaults + 0
- system knobs tuned: no
- budget: test-limit none, stop-after 7200.0s, budget-s 360s (tuning time)

## Baseline

- source: measured at the start of this run: mean of 5/5 default-config trials, 91.1 s, not in the tuning time (baseline.json)
- gen   69.08 tok/s | prompt    749.7 tok/s | TTFT  0.683 s |   14.5 ms/token | wall   17 s

## Progress

- evaluations executed: 2 ok, 12 failed/rejected, 6.0 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **0.999** (baseline = 1.000)
- changed vs default: nothing

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 749.697 | 749.531 | -0.0% (worse) |
| tg_tps (tok/s, higher is better) | 69.078 | 68.983 | -0.1% (worse) |
| ttft_s (s, lower is better) | 0.683 | 0.683 | +0.0% (worse) |
| tpot_ms (ms, lower is better) | 14.476 | 14.496 | +0.1% (worse) |
| wall_s (s, lower is better) | 16.864 | 16.927 | +0.4% (worse) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 0.999 | 68.98 | 749.5 | 0.683 | 14.5 | 17 | defaults |
| 0.945 | 65.31 | 746.8 | 0.686 | 15.3 | 18 | {'cpu_strict': True, 'vk_disable_fusion': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.67 0.26 0.14
