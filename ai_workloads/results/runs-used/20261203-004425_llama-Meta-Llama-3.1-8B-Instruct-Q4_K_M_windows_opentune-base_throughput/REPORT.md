# 20261203-004425_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_opentune-base_throughput

**OPENTUNE BASE: plain OpenTuner search over the default knob registry.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 25 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, n_gpu_layers, device, flash_attn, no_kv_offload, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_prefer_host_memory, vk_disable_host_visible_vidmem, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): none
- space file: none (default registry); seeds: defaults + 0
- system knobs tuned: no
- budget: test-limit none, stop-after 3600.0s, budget-s 1800s (tuning time)

## Baseline

- source: measured at the start of this run: mean of 5/5 default-config trials, 83.6 s, not in the tuning time (baseline.json)
- gen   68.96 tok/s | prompt    750.0 tok/s | TTFT  0.683 s |   14.5 ms/token | wall   15 s

## Progress

- evaluations executed: 52 ok, 27 failed/rejected, 30.1 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **1.040** (baseline = 1.000)
- changed vs default: {'cpu_strict': True, 'prio': '2', 'ubatch': 32, 'no_host': True, 'load_mode': 'mmap+mlock'}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 750.002 | 390.436 | -47.9% (worse) |
| tg_tps (tok/s, higher is better) | 68.964 | 71.754 | +4.0% (better) |
| ttft_s (s, lower is better) | 0.683 | 1.311 | +92.1% (worse) |
| tpot_ms (ms, lower is better) | 14.500 | 13.937 | -3.9% (better) |
| wall_s (s, lower is better) | 15.488 | 18.698 | +20.7% (worse) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 1.040 | 71.75 | 390.4 | 1.311 | 13.9 | 19 | {'cpu_strict': True, 'prio': '2', 'ubatch': 32, 'no_host': True, 'load_mode': 'mmap+mlock'} |
| 1.040 | 71.69 | 413.5 | 1.238 | 13.9 | 18 | {'prio': '2', 'ubatch': 32, 'no_host': True, 'load_mode': 'mmap+mlock', 'vk_disable_f16': True, 'vk_force_mmvq': True} |
| 1.036 | 71.46 | 390.6 | 1.311 | 14.0 | 19 | {'cpu_strict': True, 'prio': '1', 'ubatch': 32, 'no_host': True, 'load_mode': 'mmap+mlock'} |
| 1.036 | 71.44 | 390.6 | 1.311 | 14.0 | 19 | {'cpu_mask': '0xFFFFFFFF', 'cpu_strict': True, 'prio': '2', 'ubatch': 32, 'no_host': True, 'load_mode': 'mmap+mlock'} |
| 1.036 | 71.42 | 390.6 | 1.311 | 14.0 | 19 | {'cpu_mask': '0xFFFF', 'cpu_strict': True, 'prio': '2', 'ubatch': 32, 'no_host': True, 'load_mode': 'mmap+mlock'} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.15 0.15 0.13
