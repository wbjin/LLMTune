# warmup

**OPENTUNE BASE: plain OpenTuner search over the default knob registry.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Qwen3.5-4B-Q4_K_M.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 25 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, n_gpu_layers, device, flash_attn, no_kv_offload, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_prefer_host_memory, vk_disable_host_visible_vidmem, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): none
- space file: none (default registry); seeds: defaults + 0
- system knobs tuned: no
- budget: test-limit none, stop-after 3600.0s, budget-s 180s (tuning time)

## Baseline

- source: measured at the start of this run: mean of 5/5 default-config trials, 117.3 s, not in the tuning time (baseline.json)
- gen   37.30 tok/s | prompt   1479.1 tok/s | TTFT  0.346 s |   26.8 ms/token | wall   22 s

## Progress

- evaluations executed: 3 ok, 4 failed/rejected, 3.1 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **2.170** (baseline = 1.000)
- changed vs default: {'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True, 'vk_disable_async': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 1479.137 | 1529.677 | +3.4% (better) |
| tg_tps (tok/s, higher is better) | 37.305 | 80.961 | +117.0% (better) |
| ttft_s (s, lower is better) | 0.346 | 0.335 | -3.3% (better) |
| tpot_ms (ms, lower is better) | 26.806 | 12.352 | -53.9% (better) |
| wall_s (s, lower is better) | 21.918 | 12.767 | -41.8% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 2.170 | 80.96 | 1529.7 | 0.335 | 12.4 | 13 | {'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True, 'vk_disable_async': True} |
| 1.003 | 37.41 | 1479.2 | 0.346 | 26.7 | 22 | defaults |
| 1.001 | 37.36 | 1479.5 | 0.346 | 26.8 | 22 | {'n_gpu_layers': 67} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.84 1.25 2.08
