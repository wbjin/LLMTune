# 20261204-091601_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_opentune-base_throughput

**OPENTUNE BASE: plain OpenTuner search over the default knob registry.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 25 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, n_gpu_layers, device, flash_attn, no_kv_offload, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_prefer_host_memory, vk_disable_host_visible_vidmem, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): none
- space file: none (default registry); seeds: defaults + 0
- system knobs tuned: no
- budget: test-limit none, stop-after 7200.0s, budget-s 3600s (tuning time)

## Baseline

- source: measured at the start of this run: mean of 5/5 default-config trials, 91.1 s, not in the tuning time (baseline.json)
- gen   69.06 tok/s | prompt    749.6 tok/s | TTFT  0.683 s |   14.5 ms/token | wall   17 s

## Progress

- evaluations executed: 77 ok, 45 failed/rejected, 60.2 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **1.047** (baseline = 1.000)
- changed vs default: {'threads': 27, 'poll': 62, 'prio': '1', 'ubatch': 64, 'flash_attn': 'off', 'cpu_tiled_mm': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 749.614 | 303.426 | -59.5% (worse) |
| tg_tps (tok/s, higher is better) | 69.057 | 72.335 | +4.7% (better) |
| ttft_s (s, lower is better) | 0.683 | 1.687 | +147.0% (worse) |
| tpot_ms (ms, lower is better) | 14.481 | 13.825 | -4.5% (better) |
| wall_s (s, lower is better) | 16.878 | 22.547 | +33.6% (worse) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 1.047 | 72.34 | 303.4 | 1.687 | 13.8 | 23 | {'threads': 27, 'poll': 62, 'prio': '1', 'ubatch': 64, 'flash_attn': 'off', 'cpu_tiled_mm': True} |
| 1.047 | 72.33 | 301.5 | 1.698 | 13.8 | 23 | {'threads': 27, 'poll': 62, 'prio': '1', 'ubatch': 64, 'flash_attn': 'off', 'no_op_offload': True, 'cpu_tiled_mm': True, 'cpu_disable_fusion': True} |
| 1.047 | 72.32 | 302.7 | 1.691 | 13.8 | 23 | {'threads': 27, 'poll': 62, 'prio': '1', 'batch': 512, 'ubatch': 64, 'n_gpu_layers': 88, 'flash_attn': 'off', 'cpu_tiled_mm': True} |
| 1.047 | 72.31 | 303.7 | 1.686 | 13.8 | 23 | {'threads': 27, 'poll': 62, 'ubatch': 64, 'flash_attn': 'off', 'no_host': True, 'cpu_tiled_mm': True} |
| 1.047 | 72.31 | 300.9 | 1.702 | 13.8 | 23 | {'threads': 27, 'cpu_mask': '0x5555', 'poll': 76, 'prio': '1', 'ubatch': 64, 'flash_attn': 'off', 'cpu_tiled_mm': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.41 0.20 0.12
