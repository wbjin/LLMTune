# 20261204-071214_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-20pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 22 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, n_gpu_layers, flash_attn, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_disable_host_visible_vidmem, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): {'no_kv_offload': False, 'vk_prefer_host_memory': False, 'device': 'Vulkan0'}
- space file: <project>/LLMTune/ai_workloads/runs/20261204-071214_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-20pct-claude_throughput/space.json; seeds: defaults + 1
- system knobs tuned: no
- LLM restrict: claude (claude-opus-5-5), LLM call 19.6 s, 33797 tokens in, 1973 out (not in the elapsed time below; see llm_restrict.md)
- budget: test-limit none, stop-after 7200.0s, budget-s 3600s (tuning time)

## Baseline

- source: <project>/LLMTune/ai_workloads/runs/20261204-071214_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-20pct-claude_throughput/warmup/baseline.json (in-run baseline run, mean of 5 trials)
- gen   69.11 tok/s | prompt    749.9 tok/s | TTFT  0.683 s |   14.5 ms/token | wall   17 s

## Progress

- evaluations executed: 128 ok, 23 failed/rejected, 47.2 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **1.046** (baseline = 1.000)
- changed vs default: {'threads': 6, 'cpu_strict': True, 'poll': 91, 'prio': '2', 'batch': 128, 'ubatch': 32, 'n_gpu_layers': 42, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'repack': False, 'cpu_tiled_mm': True, 'vk_disable_f16': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 749.901 | 252.870 | -66.3% (worse) |
| tg_tps (tok/s, higher is better) | 69.112 | 72.261 | +4.6% (better) |
| ttft_s (s, lower is better) | 0.683 | 2.025 | +196.6% (worse) |
| tpot_ms (ms, lower is better) | 14.469 | 13.839 | -4.4% (better) |
| wall_s (s, lower is better) | 16.866 | 24.523 | +45.4% (worse) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 1.046 | 72.26 | 252.9 | 2.025 | 13.8 | 25 | {'threads': 6, 'cpu_strict': True, 'poll': 91, 'prio': '2', 'batch': 128, 'ubatch': 32, 'n_gpu_layers': 42, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'repack': False, 'cpu_tiled_mm': True, 'vk_disable_f16': True} |
| 1.046 | 72.26 | 252.9 | 2.025 | 13.8 | 24 | {'threads': 6, 'cpu_strict': True, 'poll': 91, 'prio': '2', 'batch': 128, 'ubatch': 32, 'n_gpu_layers': 42, 'flash_attn': 'off', 'no_op_offload': True, 'vk_disable_f16': True} |
| 1.045 | 72.24 | 252.9 | 2.024 | 13.8 | 24 | {'threads': 6, 'cpu_strict': True, 'poll': 91, 'prio': '2', 'batch': 128, 'ubatch': 32, 'n_gpu_layers': 42, 'flash_attn': 'off', 'no_host': True, 'vk_disable_f16': True} |
| 1.045 | 72.24 | 253.0 | 2.024 | 13.8 | 25 | {'threads': 6, 'poll': 91, 'prio': '2', 'batch': 128, 'ubatch': 32, 'n_gpu_layers': 42, 'flash_attn': 'off', 'no_op_offload': True, 'cpu_tiled_mm': True, 'vk_disable_f16': True} |
| 1.045 | 72.23 | 252.9 | 2.024 | 13.8 | 25 | {'threads': 6, 'poll': 91, 'batch': 128, 'ubatch': 32, 'n_gpu_layers': 42, 'flash_attn': 'off', 'vk_disable_f16': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.03 0.11 0.09
