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

- source: measured at the start of this run: mean of 5/5 default-config trials, 94.9 s, not in the tuning time (baseline.json)
- gen   68.04 tok/s | prompt    748.3 tok/s | TTFT  0.684 s |   14.7 ms/token | wall   17 s

## Progress

- evaluations executed: 7 ok, 10 failed/rejected, 6.9 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **1.005** (baseline = 1.000)
- changed vs default: nothing

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 748.335 | 748.612 | +0.0% (better) |
| tg_tps (tok/s, higher is better) | 68.036 | 68.392 | +0.5% (better) |
| ttft_s (s, lower is better) | 0.684 | 0.684 | -0.0% (better) |
| tpot_ms (ms, lower is better) | 14.701 | 14.622 | -0.5% (better) |
| wall_s (s, lower is better) | 17.141 | 16.989 | -0.9% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 1.005 | 68.39 | 748.6 | 0.684 | 14.6 | 17 | defaults |
| 0.996 | 67.79 | 749.3 | 0.683 | 14.8 | 18 | {'cpu_strict': True, 'vk_disable_async': True} |
| 0.996 | 67.77 | 748.7 | 0.684 | 14.8 | 17 | {'poll': 24, 'vk_force_mmvq': True} |
| 0.930 | 63.25 | 792.4 | 0.646 | 15.8 | 18 | {'vk_disable_graph_optimize': True, 'threads': 10, 'batch': 1024, 'ubatch': 1024, 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True, 'no_host': True, 'prio': '1', 'vk_disable_f16': True, 'n_gpu_layers': 75, 'poll': 44, 'cpu_strict': True, 'vk_disable_fusion': True, 'cpu_disable_fusion': True, 'repack': False, 'cpu_mask': '0x55555555', 'load_mode': 'mmap+mlock'} |
| 0.918 | 62.45 | 619.3 | 0.827 | 16.0 | 17 | {'vk_disable_graph_optimize': True, 'threads': 25, 'batch': 1024, 'ubatch': 128, 'vk_disable_async': True, 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True, 'no_host': True, 'prio': '1', 'n_gpu_layers': 91, 'poll': 88, 'flash_attn': 'on', 'vk_disable_fusion': True, 'cpu_disable_fusion': True, 'vk_force_mmvq': True, 'repack': False, 'cpu_mask': '0x55555555', 'load_mode': 'mlock'} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.37 0.19 0.11
