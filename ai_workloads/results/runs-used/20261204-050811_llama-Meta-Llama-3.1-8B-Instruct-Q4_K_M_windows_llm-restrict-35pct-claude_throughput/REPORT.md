# 20261204-050811_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-35pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 20 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, device, flash_attn, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_disable_host_visible_vidmem, vk_disable_f16, vk_disable_graph_optimize, vk_disable_async, vk_force_mmvq
- pinned (every evaluation): {'no_kv_offload': False, 'vk_prefer_host_memory': False, 'n_gpu_layers': 99, 'vk_disable_mmvq': False, 'vk_disable_fusion': False}
- space file: <project>/LLMTune/ai_workloads/runs/20261204-050811_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-35pct-claude_throughput/space.json; seeds: defaults + 1
- system knobs tuned: no
- LLM restrict: claude (claude-opus-5-5), LLM call 20.9 s, 49424 tokens in, 2077 out (not in the elapsed time below; see llm_restrict.md)
- budget: test-limit none, stop-after 7200.0s, budget-s 3600s (tuning time)

## Baseline

- source: <project>/LLMTune/ai_workloads/runs/20261204-050811_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-35pct-claude_throughput/warmup/baseline.json (in-run baseline run, mean of 5 trials)
- gen   68.98 tok/s | prompt    749.6 tok/s | TTFT  0.683 s |   14.5 ms/token | wall   17 s

## Progress

- evaluations executed: 116 ok, 16 failed/rejected, 38.8 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **1.049** (baseline = 1.000)
- changed vs default: {'threads': 11, 'cpu_mask': '0xFFFF', 'poll': 54, 'batch': 128, 'ubatch': 64, 'flash_attn': 'off', 'no_host': True, 'load_mode': 'mmap', 'cpu_tiled_mm': True, 'cpu_disable_fusion': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 749.645 | 302.736 | -59.6% (worse) |
| tg_tps (tok/s, higher is better) | 68.980 | 72.351 | +4.9% (better) |
| ttft_s (s, lower is better) | 0.683 | 1.691 | +147.6% (worse) |
| tpot_ms (ms, lower is better) | 14.497 | 13.822 | -4.7% (better) |
| wall_s (s, lower is better) | 16.992 | 22.528 | +32.6% (worse) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 1.049 | 72.35 | 302.7 | 1.691 | 13.8 | 23 | {'threads': 11, 'cpu_mask': '0xFFFF', 'poll': 54, 'batch': 128, 'ubatch': 64, 'flash_attn': 'off', 'no_host': True, 'load_mode': 'mmap', 'cpu_tiled_mm': True, 'cpu_disable_fusion': True} |
| 1.049 | 72.34 | 311.0 | 1.646 | 13.8 | 21 | {'threads': 11, 'cpu_mask': '0x5555', 'poll': 51, 'batch': 128, 'ubatch': 64, 'flash_attn': 'off', 'no_op_offload': True, 'load_mode': 'none', 'vk_disable_f16': True} |
| 1.049 | 72.33 | 311.9 | 1.642 | 13.8 | 21 | {'threads': 11, 'cpu_mask': '0x55555555', 'poll': 65, 'batch': 128, 'ubatch': 64, 'flash_attn': 'off', 'no_op_offload': True, 'load_mode': 'none', 'vk_disable_f16': True} |
| 1.048 | 72.32 | 310.2 | 1.650 | 13.8 | 21 | {'threads': 11, 'cpu_mask': '0x5555', 'poll': 51, 'prio': '2', 'batch': 128, 'ubatch': 64, 'flash_attn': 'off', 'load_mode': 'none', 'cpu_disable_fusion': True, 'vk_disable_f16': True} |
| 1.048 | 72.32 | 310.2 | 1.650 | 13.8 | 21 | {'threads': 11, 'cpu_mask': '0x5555', 'poll': 51, 'batch': 64, 'ubatch': 64, 'flash_attn': 'off', 'no_op_offload': True, 'load_mode': 'none', 'cpu_tiled_mm': True, 'vk_disable_f16': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.16 0.13 0.13
