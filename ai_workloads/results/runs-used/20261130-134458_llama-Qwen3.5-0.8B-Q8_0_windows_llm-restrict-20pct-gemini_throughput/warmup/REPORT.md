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

- source: measured at the start of this run: mean of 5/5 default-config trials, 46.2 s, not in the tuning time (baseline.json)
- gen   94.66 tok/s | prompt   5817.6 tok/s | TTFT  0.088 s |   10.6 ms/token | wall    9 s

## Progress

- evaluations executed: 10 ok, 4 failed/rejected, 6.1 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **2.044** (baseline = 1.000)
- changed vs default: {'no_op_offload': True, 'cpu_mask': '0xFFFF', 'vk_disable_async': True, 'no_host': True, 'n_gpu_layers': 26, 'cpu_disable_fusion': True, 'prio': '1', 'vk_disable_graph_optimize': True, 'load_mode': 'mmap+mlock', 'ubatch': 32, 'vk_disable_host_visible_vidmem': True, 'poll': 94, 'threads': 23}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 5817.644 | 1622.503 | -72.1% (worse) |
| tg_tps (tok/s, higher is better) | 94.660 | 193.455 | +104.4% (better) |
| ttft_s (s, lower is better) | 0.088 | 0.316 | +258.6% (worse) |
| tpot_ms (ms, lower is better) | 10.564 | 5.169 | -51.1% (better) |
| wall_s (s, lower is better) | 8.641 | 6.603 | -23.6% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 2.044 | 193.45 | 1622.5 | 0.316 | 5.2 | 7 | {'no_op_offload': True, 'cpu_mask': '0xFFFF', 'vk_disable_async': True, 'no_host': True, 'n_gpu_layers': 26, 'cpu_disable_fusion': True, 'prio': '1', 'vk_disable_graph_optimize': True, 'load_mode': 'mmap+mlock', 'ubatch': 32, 'vk_disable_host_visible_vidmem': True, 'poll': 94, 'threads': 23} |
| 1.866 | 176.61 | 1575.0 | 0.325 | 5.7 | 7 | {'vk_disable_fusion': True, 'repack': False, 'cpu_mask': '0xFFFF', 'vk_disable_async': True, 'n_gpu_layers': 27, 'cpu_disable_fusion': True, 'prio': '1', 'vk_disable_graph_optimize': True, 'load_mode': 'mmap+mlock', 'ubatch': 32, 'vk_disable_host_visible_vidmem': True, 'poll': 94, 'threads': 18} |
| 1.003 | 94.92 | 5825.7 | 0.088 | 10.5 | 9 | defaults |
| 0.962 | 91.10 | 1125.0 | 0.455 | 11.0 | 11 | {'threads': 30, 'cpu_mask': '0xFFFF', 'cpu_strict': True, 'poll': 87, 'prio': '2', 'batch': 128, 'ubatch': 128, 'n_gpu_layers': 86, 'flash_attn': 'off', 'no_host': True, 'load_mode': 'none', 'cpu_disable_fusion': True, 'vk_disable_graph_optimize': True, 'vk_force_mmvq': True} |
| 0.340 | 32.18 | 766.9 | 0.668 | 31.1 | 25 | {'no_op_offload': True, 'cpu_strict': True, 'no_kv_offload': True, 'cpu_mask': '0xFFFFFFFF', 'vk_disable_async': True, 'n_gpu_layers': 24, 'cpu_disable_fusion': True, 'vk_disable_f16': True, 'flash_attn': 'off', 'load_mode': 'mmap', 'cpu_tiled_mm': True, 'ubatch': 128, 'poll': 38, 'threads': 12} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.16 0.18 0.16
