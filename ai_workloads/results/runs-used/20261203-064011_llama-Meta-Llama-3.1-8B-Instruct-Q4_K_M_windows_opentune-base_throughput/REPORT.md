# 20261203-064011_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_opentune-base_throughput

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

- source: measured at the start of this run: mean of 5/5 default-config trials, 85.1 s, not in the tuning time (baseline.json)
- gen   67.77 tok/s | prompt    741.9 tok/s | TTFT  0.690 s |   14.8 ms/token | wall   16 s

## Progress

- evaluations executed: 115 ok, 41 failed/rejected, 60.3 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **1.067** (baseline = 1.000)
- changed vs default: {'threads': 25, 'cpu_mask': '0xFFFF', 'cpu_strict': True, 'poll': 19, 'batch': 128, 'ubatch': 64, 'flash_attn': 'off', 'no_op_offload': True, 'load_mode': 'dio', 'cpu_tiled_mm': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 741.923 | 302.696 | -59.2% (worse) |
| tg_tps (tok/s, higher is better) | 67.772 | 72.335 | +6.7% (better) |
| ttft_s (s, lower is better) | 0.690 | 1.691 | +145.1% (worse) |
| tpot_ms (ms, lower is better) | 14.755 | 13.825 | -6.3% (better) |
| wall_s (s, lower is better) | 15.753 | 19.062 | +21.0% (worse) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 1.067 | 72.34 | 302.7 | 1.691 | 13.8 | 19 | {'threads': 25, 'cpu_mask': '0xFFFF', 'cpu_strict': True, 'poll': 19, 'batch': 128, 'ubatch': 64, 'flash_attn': 'off', 'no_op_offload': True, 'load_mode': 'dio', 'cpu_tiled_mm': True} |
| 1.067 | 72.33 | 302.7 | 1.691 | 13.8 | 19 | {'threads': 25, 'cpu_strict': True, 'poll': 19, 'batch': 128, 'ubatch': 64, 'n_gpu_layers': 44, 'flash_attn': 'off', 'no_op_offload': True, 'load_mode': 'dio', 'cpu_tiled_mm': True} |
| 1.067 | 72.32 | 302.7 | 1.692 | 13.8 | 19 | {'threads': 31, 'cpu_mask': '0xFFFF', 'poll': 19, 'batch': 128, 'ubatch': 64, 'flash_attn': 'off', 'no_op_offload': True, 'load_mode': 'dio', 'cpu_tiled_mm': True, 'cpu_disable_fusion': True} |
| 1.067 | 72.31 | 302.8 | 1.691 | 13.8 | 19 | {'threads': 25, 'cpu_mask': '0xFFFFFFFF', 'cpu_strict': True, 'poll': 61, 'batch': 128, 'ubatch': 64, 'flash_attn': 'off', 'no_op_offload': True, 'load_mode': 'dio', 'cpu_tiled_mm': True} |
| 1.067 | 72.31 | 302.6 | 1.692 | 13.8 | 19 | {'threads': 13, 'cpu_mask': '0xFFFF', 'cpu_strict': True, 'poll': 19, 'batch': 128, 'ubatch': 64, 'flash_attn': 'off', 'no_op_offload': True, 'load_mode': 'dio', 'cpu_tiled_mm': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.27 0.34 0.25
