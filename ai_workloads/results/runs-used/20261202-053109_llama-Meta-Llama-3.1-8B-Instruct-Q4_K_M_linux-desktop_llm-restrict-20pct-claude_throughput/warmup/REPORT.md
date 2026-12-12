# warmup

**OPENTUNE BASE: plain OpenTuner search over the default knob registry.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 23 knobs: threads, cpu_mask, cpu_strict, poll, batch, ubatch, n_gpu_layers, device, flash_attn, no_kv_offload, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_disable_host_visible_vidmem, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): none
- space file: none (default registry); seeds: defaults + 0
- system knobs tuned: no
- budget: test-limit none, stop-after 3600.0s, budget-s 360s (tuning time)

## Baseline

- source: measured at the start of this run: mean of 5/5 default-config trials, 64.8 s, not in the tuning time (baseline.json)
- gen   77.48 tok/s | prompt   1055.9 tok/s | TTFT  0.485 s |   12.9 ms/token | wall   12 s

## Progress

- evaluations executed: 17 ok, 9 failed/rejected, 6.1 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **1.001** (baseline = 1.000)
- changed vs default: {'threads': 28, 'cpu_mask': '0xFFFF', 'cpu_strict': True, 'poll': 54, 'batch': 512}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 1055.887 | 1056.298 | +0.0% (better) |
| tg_tps (tok/s, higher is better) | 77.476 | 77.532 | +0.1% (better) |
| ttft_s (s, lower is better) | 0.485 | 0.485 | -0.0% (better) |
| tpot_ms (ms, lower is better) | 12.907 | 12.898 | -0.1% (better) |
| wall_s (s, lower is better) | 12.221 | 12.231 | +0.1% (worse) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 1.001 | 77.53 | 1056.3 | 0.485 | 12.9 | 12 | {'threads': 28, 'cpu_mask': '0xFFFF', 'cpu_strict': True, 'poll': 54, 'batch': 512} |
| 1.001 | 77.52 | 1055.1 | 0.485 | 12.9 | 12 | {'threads': 28, 'cpu_mask': '0xFFFF', 'cpu_strict': True, 'poll': 54, 'batch': 512, 'n_gpu_layers': 86} |
| 1.000 | 77.51 | 1055.9 | 0.485 | 12.9 | 12 | {'threads': 28, 'cpu_mask': '0xFFFF', 'cpu_strict': True, 'poll': 68, 'batch': 1024} |
| 1.000 | 77.50 | 1058.5 | 0.484 | 12.9 | 12 | {'threads': 28, 'cpu_strict': True, 'poll': 54, 'batch': 512} |
| 1.000 | 77.48 | 1056.4 | 0.485 | 12.9 | 12 | defaults |

## Run conditions (at start)

- load average before (1/5/15 min): 0.52 0.49 0.65
