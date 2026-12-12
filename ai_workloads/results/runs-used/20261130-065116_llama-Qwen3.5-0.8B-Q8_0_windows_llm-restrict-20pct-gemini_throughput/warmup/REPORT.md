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

- source: measured at the start of this run: mean of 5/5 default-config trials, 44.6 s, not in the tuning time (baseline.json)
- gen   97.79 tok/s | prompt   5957.9 tok/s | TTFT  0.086 s |   10.2 ms/token | wall    8 s

## Progress

- evaluations executed: 23 ok, 11 failed/rejected, 6.5 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **2.146** (baseline = 1.000)
- changed vs default: {'threads': 26, 'cpu_mask': '0xFFFF', 'n_gpu_layers': 38, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'load_mode': 'mmap', 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 5957.911 | 6558.479 | +10.1% (better) |
| tg_tps (tok/s, higher is better) | 97.793 | 209.862 | +114.6% (better) |
| ttft_s (s, lower is better) | 0.086 | 0.078 | -9.2% (better) |
| tpot_ms (ms, lower is better) | 10.226 | 4.765 | -53.4% (better) |
| wall_s (s, lower is better) | 8.357 | 4.807 | -42.5% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 2.146 | 209.86 | 6558.5 | 0.078 | 4.8 | 5 | {'threads': 26, 'cpu_mask': '0xFFFF', 'n_gpu_layers': 38, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'load_mode': 'mmap', 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True} |
| 2.135 | 208.75 | 3340.7 | 0.153 | 4.8 | 5 | {'threads': 26, 'cpu_mask': '0xFFFF', 'ubatch': 64, 'n_gpu_layers': 38, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True} |
| 2.134 | 208.67 | 6529.3 | 0.078 | 4.8 | 5 | {'n_gpu_layers': 38, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'repack': False, 'load_mode': 'mmap', 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True} |
| 2.114 | 206.75 | 6533.6 | 0.078 | 4.8 | 5 | {'n_gpu_layers': 38, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'load_mode': 'mmap', 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True} |
| 2.103 | 205.71 | 6261.2 | 0.082 | 4.9 | 5 | {'n_gpu_layers': 38, 'no_op_offload': True, 'load_mode': 'mmap', 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.29 0.19 0.18
