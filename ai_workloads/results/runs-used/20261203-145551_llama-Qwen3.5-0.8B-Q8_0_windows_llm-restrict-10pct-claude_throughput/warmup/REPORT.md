# warmup

**OPENTUNE BASE: plain OpenTuner search over the default knob registry.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Qwen3.5-0.8B-Q8_0.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 25 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, n_gpu_layers, device, flash_attn, no_kv_offload, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_prefer_host_memory, vk_disable_host_visible_vidmem, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): none
- space file: none (default registry); seeds: defaults + 0
- system knobs tuned: no
- budget: test-limit none, stop-after 3600.0s, budget-s 180s (tuning time)

## Baseline

- source: measured at the start of this run: mean of 5/5 default-config trials, 44.3 s, not in the tuning time (baseline.json)
- gen   97.93 tok/s | prompt   6232.1 tok/s | TTFT  0.082 s |   10.2 ms/token | wall    8 s

## Progress

- evaluations executed: 8 ok, 7 failed/rejected, 3.1 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **2.119** (baseline = 1.000)
- changed vs default: {'threads': 19, 'cpu_mask': '0xFFFFFFFF', 'cpu_strict': True, 'poll': 13, 'prio': '2', 'batch': 1024, 'ubatch': 1024, 'n_gpu_layers': 85, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'repack': False, 'load_mode': 'mmap+mlock', 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 6232.124 | 6526.634 | +4.7% (better) |
| tg_tps (tok/s, higher is better) | 97.934 | 207.512 | +111.9% (better) |
| ttft_s (s, lower is better) | 0.082 | 0.078 | -4.5% (better) |
| tpot_ms (ms, lower is better) | 10.211 | 4.819 | -52.8% (better) |
| wall_s (s, lower is better) | 8.305 | 4.870 | -41.4% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 2.119 | 207.51 | 6526.6 | 0.078 | 4.8 | 5 | {'threads': 19, 'cpu_mask': '0xFFFFFFFF', 'cpu_strict': True, 'poll': 13, 'prio': '2', 'batch': 1024, 'ubatch': 1024, 'n_gpu_layers': 85, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'repack': False, 'load_mode': 'mmap+mlock', 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True} |
| 2.082 | 203.94 | 6408.5 | 0.080 | 4.9 | 5 | {'threads': 19, 'cpu_mask': '0xFFFFFFFF', 'poll': 13, 'prio': '1', 'batch': 1024, 'ubatch': 1024, 'n_gpu_layers': 85, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'load_mode': 'mmap+mlock', 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_graph_optimize': True, 'vk_disable_mmvq': True} |
| 1.876 | 183.73 | 5897.4 | 0.087 | 5.4 | 5 | {'threads': 19, 'cpu_mask': '0x55555555', 'poll': 25, 'prio': '1', 'n_gpu_layers': 85, 'no_op_offload': True, 'no_host': True, 'load_mode': 'mmap', 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_fusion': True, 'vk_disable_graph_optimize': True, 'vk_disable_mmvq': True} |
| 1.002 | 98.09 | 6258.6 | 0.082 | 10.2 | 8 | defaults |
| 0.442 | 43.25 | 457.6 | 1.119 | 23.1 | 23 | {'cpu_strict': True, 'no_op_offload': True, 'threads': 7, 'poll': 18, 'flash_attn': 'on', 'load_mode': 'dio', 'vk_disable_f16': True, 'ubatch': 64, 'batch': 1024, 'n_gpu_layers': 8, 'vk_force_mmvq': True, 'no_kv_offload': True, 'cpu_tiled_mm': True, 'vk_disable_graph_optimize': True, 'repack': False} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.13 0.09 0.09
