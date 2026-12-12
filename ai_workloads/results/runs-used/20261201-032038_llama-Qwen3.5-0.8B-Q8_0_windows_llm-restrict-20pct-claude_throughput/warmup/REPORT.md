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
- gen   97.61 tok/s | prompt   6293.8 tok/s | TTFT  0.081 s |   10.2 ms/token | wall    8 s

## Progress

- evaluations executed: 19 ok, 1 failed/rejected, 6.0 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **2.152** (baseline = 1.000)
- changed vs default: {'threads': 32, 'cpu_mask': '0xFFFFFFFF', 'cpu_strict': True, 'poll': 13, 'batch': 64, 'ubatch': 32, 'n_gpu_layers': 32, 'flash_attn': 'off', 'no_host': True, 'repack': False, 'load_mode': 'none', 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True, 'vk_disable_mmvq': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 6293.788 | 1764.526 | -72.0% (worse) |
| tg_tps (tok/s, higher is better) | 97.608 | 210.040 | +115.2% (better) |
| ttft_s (s, lower is better) | 0.081 | 0.290 | +256.7% (worse) |
| tpot_ms (ms, lower is better) | 10.245 | 4.761 | -53.5% (better) |
| wall_s (s, lower is better) | 8.359 | 5.722 | -31.6% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 2.152 | 210.04 | 1764.5 | 0.290 | 4.8 | 6 | {'threads': 32, 'cpu_mask': '0xFFFFFFFF', 'cpu_strict': True, 'poll': 13, 'batch': 64, 'ubatch': 32, 'n_gpu_layers': 32, 'flash_attn': 'off', 'no_host': True, 'repack': False, 'load_mode': 'none', 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True, 'vk_disable_mmvq': True} |
| 2.086 | 203.63 | 1757.9 | 0.291 | 4.9 | 6 | {'threads': 32, 'cpu_mask': '0xFFFFFFFF', 'cpu_strict': True, 'poll': 72, 'ubatch': 32, 'n_gpu_layers': 32, 'flash_attn': 'off', 'no_host': True, 'repack': False, 'load_mode': 'none', 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True, 'vk_disable_graph_optimize': True} |
| 2.083 | 203.30 | 1760.3 | 0.291 | 4.9 | 6 | {'threads': 32, 'cpu_mask': '0xFFFFFFFF', 'cpu_strict': True, 'poll': 13, 'ubatch': 32, 'n_gpu_layers': 32, 'flash_attn': 'off', 'no_host': True, 'repack': False, 'load_mode': 'none', 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True, 'vk_disable_graph_optimize': True, 'vk_disable_mmvq': True} |
| 2.067 | 201.77 | 1708.3 | 0.300 | 5.0 | 6 | {'threads': 32, 'cpu_mask': '0xFFFFFFFF', 'cpu_strict': True, 'poll': 36, 'ubatch': 32, 'n_gpu_layers': 91, 'repack': False, 'load_mode': 'mlock', 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True, 'vk_disable_graph_optimize': True, 'vk_disable_mmvq': True} |
| 2.065 | 201.59 | 1707.9 | 0.300 | 5.0 | 6 | {'threads': 32, 'cpu_mask': '0xFFFFFFFF', 'cpu_strict': True, 'poll': 13, 'ubatch': 32, 'n_gpu_layers': 91, 'no_host': True, 'repack': False, 'load_mode': 'mlock', 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True, 'vk_disable_graph_optimize': True, 'vk_disable_mmvq': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.07 0.15 0.15
