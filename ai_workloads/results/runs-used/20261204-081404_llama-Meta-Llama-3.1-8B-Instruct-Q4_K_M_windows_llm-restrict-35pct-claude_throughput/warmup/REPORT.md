# warmup

**OPENTUNE BASE: plain OpenTuner search over the default knob registry.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 25 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, n_gpu_layers, device, flash_attn, no_kv_offload, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_prefer_host_memory, vk_disable_host_visible_vidmem, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): none
- space file: none (default registry); seeds: defaults + 0
- system knobs tuned: no
- budget: test-limit none, stop-after 7200.0s, budget-s 1260s (tuning time)

## Baseline

- source: measured at the start of this run: mean of 5/5 default-config trials, 91.3 s, not in the tuning time (baseline.json)
- gen   68.84 tok/s | prompt    748.8 tok/s | TTFT  0.684 s |   14.5 ms/token | wall   17 s

## Progress

- evaluations executed: 32 ok, 18 failed/rejected, 21.1 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **1.033** (baseline = 1.000)
- changed vs default: {'cpu_mask': '0xFFFFFFFF', 'cpu_strict': True, 'ubatch': 64, 'n_gpu_layers': 65, 'flash_attn': 'on', 'repack': False, 'cpu_disable_fusion': True, 'vk_disable_graph_optimize': True, 'vk_force_mmvq': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 748.756 | 323.761 | -56.8% (worse) |
| tg_tps (tok/s, higher is better) | 68.839 | 71.098 | +3.3% (better) |
| ttft_s (s, lower is better) | 0.684 | 1.581 | +131.3% (worse) |
| tpot_ms (ms, lower is better) | 14.527 | 14.065 | -3.2% (better) |
| wall_s (s, lower is better) | 16.901 | 22.303 | +32.0% (worse) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 1.033 | 71.10 | 323.8 | 1.581 | 14.1 | 22 | {'cpu_mask': '0xFFFFFFFF', 'cpu_strict': True, 'ubatch': 64, 'n_gpu_layers': 65, 'flash_attn': 'on', 'repack': False, 'cpu_disable_fusion': True, 'vk_disable_graph_optimize': True, 'vk_force_mmvq': True} |
| 1.019 | 70.18 | 329.3 | 1.555 | 14.2 | 22 | {'cpu_mask': '0xFFFF', 'cpu_strict': True, 'prio': '2', 'ubatch': 64, 'n_gpu_layers': 65, 'flash_attn': 'on', 'repack': False, 'vk_disable_mmvq': True} |
| 1.011 | 69.60 | 328.7 | 1.557 | 14.4 | 22 | {'cpu_mask': '0x55555555', 'poll': 51, 'prio': '2', 'batch': 4096, 'ubatch': 64, 'n_gpu_layers': 65, 'flash_attn': 'on', 'repack': False, 'cpu_disable_fusion': True, 'vk_disable_async': True, 'vk_disable_mmvq': True} |
| 1.005 | 69.19 | 404.7 | 1.265 | 14.5 | 20 | {'cpu_mask': '0xFFFF', 'ubatch': 128, 'n_gpu_layers': 67, 'repack': False, 'vk_disable_f16': True} |
| 1.004 | 69.15 | 405.1 | 1.264 | 14.5 | 20 | {'threads': 27, 'cpu_mask': '0xFFFF', 'ubatch': 128, 'n_gpu_layers': 67, 'repack': False, 'cpu_tiled_mm': True, 'vk_disable_f16': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 2.62 0.63 0.26
