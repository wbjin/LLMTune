# warmup

**OPENTUNE BASE: plain OpenTuner search over the default knob registry.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Qwen3.5-4B-Q4_K_M.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 25 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, n_gpu_layers, device, flash_attn, no_kv_offload, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_prefer_host_memory, vk_disable_host_visible_vidmem, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): none
- space file: none (default registry); seeds: defaults + 0
- system knobs tuned: no
- budget: test-limit none, stop-after 3600.0s, budget-s 900s (tuning time)

## Baseline

- source: measured at the start of this run: mean of 5/5 default-config trials, 115.9 s, not in the tuning time (baseline.json)
- gen   37.55 tok/s | prompt   1479.0 tok/s | TTFT  0.346 s |   26.6 ms/token | wall   22 s

## Progress

- evaluations executed: 22 ok, 22 failed/rejected, 15.0 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **2.195** (baseline = 1.000)
- changed vs default: {'cpu_mask': '0x5555', 'ubatch': 1024, 'repack': False, 'load_mode': 'mmap+mlock', 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_mmvq': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 1479.010 | 1477.671 | -0.1% (worse) |
| tg_tps (tok/s, higher is better) | 37.547 | 82.430 | +119.5% (better) |
| ttft_s (s, lower is better) | 0.346 | 0.346 | +0.1% (worse) |
| tpot_ms (ms, lower is better) | 26.633 | 12.131 | -54.5% (better) |
| wall_s (s, lower is better) | 21.814 | 12.573 | -42.4% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 2.195 | 82.43 | 1477.7 | 0.346 | 12.1 | 13 | {'cpu_mask': '0x5555', 'ubatch': 1024, 'repack': False, 'load_mode': 'mmap+mlock', 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_mmvq': True} |
| 2.193 | 82.33 | 1476.3 | 0.347 | 12.1 | 11 | {'cpu_mask': '0x5555', 'ubatch': 1024, 'load_mode': 'none', 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_mmvq': True} |
| 2.193 | 82.33 | 1477.8 | 0.346 | 12.1 | 11 | {'cpu_mask': '0x5555', 'poll': 31, 'ubatch': 1024, 'repack': False, 'load_mode': 'none', 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_mmvq': True} |
| 2.188 | 82.15 | 1478.7 | 0.346 | 12.2 | 11 | {'cpu_mask': '0x5555', 'poll': 6, 'ubatch': 1024, 'load_mode': 'none', 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_mmvq': True} |
| 2.182 | 81.93 | 1474.1 | 0.347 | 12.2 | 12 | {'threads': 19, 'cpu_mask': '0x5555', 'ubatch': 1024, 'n_gpu_layers': 91, 'load_mode': 'mlock', 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.14 0.09 0.10
