# 20261130-130921_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-gemini_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Qwen3.5-0.8B-Q8_0.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 24 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, n_gpu_layers, flash_attn, no_kv_offload, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_prefer_host_memory, vk_disable_host_visible_vidmem, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): {'device': 'Vulkan0'}
- space file: <project>/LLMTune/ai_workloads/runs/20261130-130921_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-gemini_throughput/space.json; seeds: defaults + 0
- system knobs tuned: no
- LLM restrict: gemini (gemini-3.6-flash), LLM call 36.0 s, 4662 tokens in, 678 out (not in the elapsed time below; see llm_restrict.md)
- budget: test-limit none, stop-after 3600.0s, budget-s 1800s (tuning time)

## Baseline

- source: measured at the start of this run: mean of 5/5 default-config trials, 48.6 s, not in the tuning time (baseline.json)
- gen   89.97 tok/s | prompt   5734.9 tok/s | TTFT  0.089 s |   11.1 ms/token | wall    9 s

## Progress

- evaluations executed: 109 ok, 30 failed/rejected, 30.0 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **2.310** (baseline = 1.000)
- changed vs default: {'threads': 15, 'poll': 53, 'batch': 1024, 'ubatch': 1024, 'n_gpu_layers': 64, 'flash_attn': 'off', 'no_op_offload': True, 'load_mode': 'none', 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_mmvq': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 5734.932 | 6482.984 | +13.0% (better) |
| tg_tps (tok/s, higher is better) | 89.967 | 207.794 | +131.0% (better) |
| ttft_s (s, lower is better) | 0.089 | 0.079 | -11.6% (better) |
| tpot_ms (ms, lower is better) | 11.117 | 4.812 | -56.7% (better) |
| wall_s (s, lower is better) | 9.100 | 4.511 | -50.4% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 2.310 | 207.79 | 6483.0 | 0.079 | 4.8 | 5 | {'threads': 15, 'poll': 53, 'batch': 1024, 'ubatch': 1024, 'n_gpu_layers': 64, 'flash_attn': 'off', 'no_op_offload': True, 'load_mode': 'none', 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_mmvq': True} |
| 2.308 | 207.68 | 6506.2 | 0.079 | 4.8 | 5 | {'threads': 15, 'poll': 53, 'ubatch': 1024, 'n_gpu_layers': 64, 'flash_attn': 'off', 'no_op_offload': True, 'load_mode': 'none', 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True} |
| 2.307 | 207.53 | 6513.5 | 0.079 | 4.8 | 5 | {'threads': 15, 'cpu_strict': True, 'poll': 53, 'prio': '1', 'batch': 1024, 'ubatch': 1024, 'n_gpu_layers': 64, 'flash_attn': 'off', 'no_op_offload': True, 'load_mode': 'none', 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_mmvq': True} |
| 2.303 | 207.21 | 6509.9 | 0.079 | 4.8 | 5 | {'threads': 15, 'poll': 53, 'batch': 1024, 'ubatch': 1024, 'n_gpu_layers': 64, 'flash_attn': 'off', 'no_op_offload': True, 'load_mode': 'none', 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True} |
| 2.303 | 207.17 | 6505.0 | 0.079 | 4.8 | 5 | {'threads': 9, 'poll': 53, 'batch': 1024, 'ubatch': 1024, 'n_gpu_layers': 64, 'flash_attn': 'off', 'no_op_offload': True, 'load_mode': 'none', 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.15 0.14 0.10
