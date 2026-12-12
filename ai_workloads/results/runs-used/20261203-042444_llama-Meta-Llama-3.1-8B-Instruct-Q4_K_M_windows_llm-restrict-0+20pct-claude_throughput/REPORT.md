# 20261203-042444_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-0+20pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 17 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, flash_attn, no_op_offload, no_host, load_mode, vk_disable_host_visible_vidmem, vk_disable_f16, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): {'n_gpu_layers': 99, 'no_kv_offload': False, 'vk_prefer_host_memory': False, 'device': 'Vulkan0', 'vk_disable_fusion': False, 'repack': False, 'cpu_tiled_mm': False, 'cpu_disable_fusion': False}
- space file: <project>/LLMTune/ai_workloads/runs/20261203-042444_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-0+20pct-claude_throughput/space_2.json; seeds: defaults + 1
- system knobs tuned: no
- LLM restrict: claude (claude-opus-5-5), LLM call 17.8 s, 23563 tokens in, 2060 out (not in the elapsed time below; see llm_restrict.md)
- budget: test-limit none, stop-after 3600.0s, budget-s 1800s (tuning time)

## Baseline

- source: <project>/LLMTune/ai_workloads/runs/20261203-042444_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-0+20pct-claude_throughput/baseline.json (in-run baseline run, mean of 5 trials)
- gen   68.97 tok/s | prompt    750.0 tok/s | TTFT  0.683 s |   14.5 ms/token | wall   15 s

## Progress

- evaluations executed: 77 ok, 18 failed/rejected, 23.6 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **1.049** (baseline = 1.000)
- changed vs default: {'repack': False, 'threads': 13, 'cpu_mask': '0xFFFF', 'poll': 45, 'batch': 128, 'ubatch': 64, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'load_mode': 'dio'}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 749.976 | 302.948 | -59.6% (worse) |
| tg_tps (tok/s, higher is better) | 68.975 | 72.355 | +4.9% (better) |
| ttft_s (s, lower is better) | 0.683 | 1.690 | +147.6% (worse) |
| tpot_ms (ms, lower is better) | 14.498 | 13.821 | -4.7% (better) |
| wall_s (s, lower is better) | 15.473 | 19.029 | +23.0% (worse) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 1.049 | 72.35 | 302.9 | 1.690 | 13.8 | 19 | {'repack': False, 'threads': 13, 'cpu_mask': '0xFFFF', 'poll': 45, 'batch': 128, 'ubatch': 64, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'load_mode': 'dio'} |
| 1.049 | 72.33 | 302.7 | 1.691 | 13.8 | 19 | {'repack': False, 'threads': 13, 'cpu_mask': '0xFFFF', 'poll': 98, 'batch': 128, 'ubatch': 64, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'load_mode': 'none'} |
| 1.049 | 72.33 | 303.0 | 1.690 | 13.8 | 19 | {'repack': False, 'threads': 28, 'cpu_mask': '0xFFFF', 'poll': 45, 'batch': 128, 'ubatch': 64, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'load_mode': 'dio'} |
| 1.049 | 72.33 | 302.8 | 1.691 | 13.8 | 19 | {'repack': False, 'threads': 21, 'cpu_mask': '0xFFFF', 'poll': 45, 'prio': '1', 'batch': 128, 'ubatch': 64, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'load_mode': 'dio'} |
| 1.049 | 72.33 | 301.3 | 1.699 | 13.8 | 19 | {'repack': False, 'threads': 21, 'cpu_mask': '0xFFFF', 'poll': 45, 'ubatch': 64, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'load_mode': 'dio'} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.14 0.11 0.14
