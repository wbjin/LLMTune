# 20261203-055231_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-20pct-gemini_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 23 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, n_gpu_layers, flash_attn, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_prefer_host_memory, vk_disable_host_visible_vidmem, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): {'device': 'Vulkan0', 'no_kv_offload': False}
- space file: <project>/LLMTune/ai_workloads/runs/20261203-055231_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-20pct-gemini_throughput/space.json; seeds: defaults + 1
- system knobs tuned: no
- LLM restrict: gemini (gemini-3.6-flash), LLM call 20.9 s, 13690 tokens in, 1529 out (not in the elapsed time below; see llm_restrict.md)
- budget: test-limit none, stop-after 3600.0s, budget-s 1800s (tuning time)

## Baseline

- source: <project>/LLMTune/ai_workloads/runs/20261203-055231_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-20pct-gemini_throughput/warmup/baseline.json (in-run baseline run, mean of 5 trials)
- gen   68.97 tok/s | prompt    750.8 tok/s | TTFT  0.682 s |   14.5 ms/token | wall   15 s

## Progress

- evaluations executed: 27 ok, 34 failed/rejected, 24.0 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **1.002** (baseline = 1.000)
- changed vs default: {'threads': 15, 'cpu_strict': True, 'batch': 4096, 'ubatch': 256, 'n_gpu_layers': 90, 'no_host': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 750.788 | 429.210 | -42.8% (worse) |
| tg_tps (tok/s, higher is better) | 68.966 | 69.075 | +0.2% (better) |
| ttft_s (s, lower is better) | 0.682 | 1.193 | +74.9% (worse) |
| tpot_ms (ms, lower is better) | 14.500 | 14.477 | -0.2% (better) |
| wall_s (s, lower is better) | 15.437 | 18.289 | +18.5% (worse) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 1.002 | 69.08 | 429.2 | 1.193 | 14.5 | 18 | {'threads': 15, 'cpu_strict': True, 'batch': 4096, 'ubatch': 256, 'n_gpu_layers': 90, 'no_host': True} |
| 0.999 | 68.93 | 751.8 | 0.681 | 14.5 | 15 | defaults |
| 0.996 | 68.67 | 427.4 | 1.198 | 14.6 | 19 | {'threads': 15, 'cpu_strict': True, 'batch': 512, 'ubatch': 256, 'n_gpu_layers': 90, 'no_host': True} |
| 0.996 | 68.67 | 749.5 | 0.683 | 14.6 | 16 | {'threads': 15, 'cpu_strict': True, 'batch': 4096, 'ubatch': 2048, 'n_gpu_layers': 90, 'no_host': True, 'cpu_disable_fusion': True} |
| 0.994 | 68.53 | 427.5 | 1.198 | 14.6 | 18 | {'threads': 14, 'cpu_mask': '0xFFFF', 'cpu_strict': True, 'batch': 4096, 'ubatch': 256, 'n_gpu_layers': 85, 'flash_attn': 'on', 'no_op_offload': True, 'no_host': True, 'repack': False, 'cpu_disable_fusion': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.21 0.13 0.10
