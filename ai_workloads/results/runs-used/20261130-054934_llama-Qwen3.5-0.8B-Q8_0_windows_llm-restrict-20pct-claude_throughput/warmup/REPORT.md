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

- source: measured at the start of this run: mean of 5/5 default-config trials, 44.8 s, not in the tuning time (baseline.json)
- gen   97.49 tok/s | prompt   5947.7 tok/s | TTFT  0.086 s |   10.3 ms/token | wall    8 s

## Progress

- evaluations executed: 21 ok, 4 failed/rejected, 6.1 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **2.124** (baseline = 1.000)
- changed vs default: {'cpu_mask': '0x55555555', 'cpu_strict': True, 'ubatch': 32, 'no_op_offload': True, 'repack': False, 'load_mode': 'none', 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 5947.656 | 1716.142 | -71.1% (worse) |
| tg_tps (tok/s, higher is better) | 97.493 | 207.110 | +112.4% (better) |
| ttft_s (s, lower is better) | 0.086 | 0.298 | +246.6% (worse) |
| tpot_ms (ms, lower is better) | 10.257 | 4.828 | -52.9% (better) |
| wall_s (s, lower is better) | 8.415 | 5.871 | -30.2% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 2.124 | 207.11 | 1716.1 | 0.298 | 4.8 | 6 | {'cpu_mask': '0x55555555', 'cpu_strict': True, 'ubatch': 32, 'no_op_offload': True, 'repack': False, 'load_mode': 'none', 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True} |
| 2.038 | 198.66 | 1667.8 | 0.307 | 5.0 | 6 | {'cpu_mask': '0x55555555', 'ubatch': 32, 'no_op_offload': True, 'repack': False, 'load_mode': 'none', 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_graph_optimize': True, 'vk_disable_async': True} |
| 1.001 | 97.62 | 5954.5 | 0.086 | 10.2 | 8 | {'repack': False, 'load_mode': 'none'} |
| 1.001 | 97.59 | 5951.9 | 0.086 | 10.2 | 8 | {'repack': False} |
| 1.000 | 97.54 | 5936.3 | 0.086 | 10.3 | 8 | {'batch': 1024, 'repack': False, 'cpu_disable_fusion': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.14 0.13 0.10
