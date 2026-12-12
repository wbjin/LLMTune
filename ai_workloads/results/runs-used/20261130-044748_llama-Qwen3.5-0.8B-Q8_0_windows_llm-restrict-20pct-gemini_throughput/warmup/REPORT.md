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
- gen   97.78 tok/s | prompt   5950.9 tok/s | TTFT  0.086 s |   10.2 ms/token | wall    8 s

## Progress

- evaluations executed: 21 ok, 6 failed/rejected, 6.0 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **1.951** (baseline = 1.000)
- changed vs default: {'cpu_strict': True, 'prio': '1', 'n_gpu_layers': 80, 'flash_attn': 'on', 'no_host': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True, 'vk_disable_fusion': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 5950.880 | 6163.002 | +3.6% (better) |
| tg_tps (tok/s, higher is better) | 97.783 | 190.786 | +95.1% (better) |
| ttft_s (s, lower is better) | 0.086 | 0.083 | -3.4% (better) |
| tpot_ms (ms, lower is better) | 10.227 | 5.241 | -48.7% (better) |
| wall_s (s, lower is better) | 8.354 | 5.136 | -38.5% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 1.951 | 190.79 | 6163.0 | 0.083 | 5.2 | 5 | {'cpu_strict': True, 'prio': '1', 'n_gpu_layers': 80, 'flash_attn': 'on', 'no_host': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True, 'vk_disable_fusion': True} |
| 1.933 | 189.00 | 6146.4 | 0.083 | 5.3 | 5 | {'cpu_strict': True, 'n_gpu_layers': 80, 'flash_attn': 'on', 'no_host': True, 'load_mode': 'dio', 'cpu_tiled_mm': True, 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True, 'vk_disable_fusion': True, 'vk_disable_async': True} |
| 1.008 | 98.55 | 5964.6 | 0.086 | 10.1 | 8 | {'prio': '1', 'cpu_tiled_mm': True} |
| 1.003 | 98.10 | 5954.0 | 0.086 | 10.2 | 8 | {'poll': 90, 'prio': '1', 'ubatch': 1024, 'cpu_tiled_mm': True} |
| 1.002 | 97.97 | 5963.1 | 0.086 | 10.2 | 8 | {'prio': '1'} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.22 0.18 0.12
