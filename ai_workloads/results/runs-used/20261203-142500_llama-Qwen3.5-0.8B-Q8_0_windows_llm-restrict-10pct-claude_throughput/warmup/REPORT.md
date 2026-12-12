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

- source: measured at the start of this run: mean of 5/5 default-config trials, 44.8 s, not in the tuning time (baseline.json)
- gen   97.22 tok/s | prompt   6218.0 tok/s | TTFT  0.082 s |   10.3 ms/token | wall    8 s

## Progress

- evaluations executed: 6 ok, 3 failed/rejected, 3.1 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **0.997** (baseline = 1.000)
- changed vs default: nothing

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 6217.972 | 6216.813 | -0.0% (worse) |
| tg_tps (tok/s, higher is better) | 97.221 | 96.890 | -0.3% (worse) |
| ttft_s (s, lower is better) | 0.082 | 0.082 | +0.0% (worse) |
| tpot_ms (ms, lower is better) | 10.286 | 10.321 | +0.3% (worse) |
| wall_s (s, lower is better) | 8.388 | 8.398 | +0.1% (worse) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 0.997 | 96.89 | 6216.8 | 0.082 | 10.3 | 8 | defaults |
| 0.330 | 32.04 | 652.9 | 0.784 | 31.2 | 26 | {'threads': 22, 'cpu_mask': '0xFFFFFFFF', 'poll': 65, 'prio': '2', 'batch': 64, 'ubatch': 32, 'n_gpu_layers': 49, 'flash_attn': 'on', 'no_kv_offload': True, 'no_host': True, 'repack': False, 'load_mode': 'mlock', 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True, 'vk_disable_graph_optimize': True} |
| 0.297 | 28.87 | 3893.8 | 0.131 | 34.6 | 24 | {'vk_disable_f16': True, 'cpu_strict': True, 'poll': 2, 'threads': 31, 'n_gpu_layers': 91, 'no_kv_offload': True, 'vk_disable_graph_optimize': True, 'repack': False, 'load_mode': 'dio', 'cpu_tiled_mm': True, 'flash_attn': 'on'} |
| 0.283 | 27.49 | 823.6 | 0.622 | 36.4 | 28 | {'batch': 128, 'vk_disable_f16': True, 'vk_disable_mmvq': True, 'no_op_offload': True, 'poll': 34, 'vk_disable_fusion': True, 'threads': 31, 'n_gpu_layers': 48, 'ubatch': 128, 'no_kv_offload': True, 'repack': False} |
| 0.154 | 15.01 | 806.9 | 0.634 | 66.6 | 48 | {'batch': 4096, 'prio': '2', 'poll': 8, 'vk_disable_fusion': True, 'vk_force_mmvq': True, 'threads': 2, 'cpu_mask': '0x55555555', 'n_gpu_layers': 24, 'vk_prefer_host_memory': True, 'ubatch': 256, 'repack': False, 'cpu_tiled_mm': True, 'flash_attn': 'on'} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.26 0.18 0.07
