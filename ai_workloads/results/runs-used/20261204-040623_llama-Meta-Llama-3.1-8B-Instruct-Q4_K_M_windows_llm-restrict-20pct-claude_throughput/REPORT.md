# 20261204-040623_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-20pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 16 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, flash_attn, no_op_offload, no_host, load_mode, vk_disable_host_visible_vidmem, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async
- pinned (every evaluation): {'n_gpu_layers': 99, 'no_kv_offload': False, 'vk_prefer_host_memory': False, 'device': 'Vulkan0', 'repack': True, 'cpu_tiled_mm': False, 'cpu_disable_fusion': False, 'vk_disable_mmvq': False, 'vk_force_mmvq': False}
- space file: <project>/LLMTune/ai_workloads/runs/20261204-040623_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-20pct-claude_throughput/space.json; seeds: defaults + 1
- system knobs tuned: no
- LLM restrict: claude (claude-opus-5-5), LLM call 25.8 s, 26568 tokens in, 2850 out (not in the elapsed time below; see llm_restrict.md)
- budget: test-limit none, stop-after 7200.0s, budget-s 3600s (tuning time)

## Baseline

- source: <project>/LLMTune/ai_workloads/runs/20261204-040623_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-20pct-claude_throughput/warmup/baseline.json (in-run baseline run, mean of 5 trials)
- gen   69.08 tok/s | prompt    749.7 tok/s | TTFT  0.683 s |   14.5 ms/token | wall   17 s

## Progress

- evaluations executed: 138 ok, 5 failed/rejected, 47.4 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **1.047** (baseline = 1.000)
- changed vs default: {'threads': 14, 'poll': 46, 'prio': '1', 'batch': 4096, 'ubatch': 64, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'load_mode': 'mmap', 'vk_disable_f16': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 749.717 | 309.187 | -58.8% (worse) |
| tg_tps (tok/s, higher is better) | 69.078 | 72.335 | +4.7% (better) |
| ttft_s (s, lower is better) | 0.683 | 1.656 | +142.5% (worse) |
| tpot_ms (ms, lower is better) | 14.476 | 13.825 | -4.5% (better) |
| wall_s (s, lower is better) | 16.867 | 22.319 | +32.3% (worse) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 1.047 | 72.34 | 309.2 | 1.656 | 13.8 | 22 | {'threads': 14, 'poll': 46, 'prio': '1', 'batch': 4096, 'ubatch': 64, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'load_mode': 'mmap', 'vk_disable_f16': True} |
| 1.047 | 72.33 | 311.0 | 1.646 | 13.8 | 21 | {'threads': 14, 'poll': 46, 'prio': '1', 'batch': 4096, 'ubatch': 64, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'load_mode': 'none', 'vk_disable_f16': True} |
| 1.047 | 72.33 | 311.6 | 1.643 | 13.8 | 22 | {'threads': 14, 'cpu_mask': '0x55555555', 'poll': 65, 'prio': '1', 'batch': 4096, 'ubatch': 64, 'flash_attn': 'off', 'no_op_offload': True, 'load_mode': 'mmap', 'vk_disable_f16': True} |
| 1.047 | 72.32 | 311.7 | 1.643 | 13.8 | 20 | {'threads': 15, 'poll': 46, 'batch': 4096, 'ubatch': 64, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'load_mode': 'none', 'vk_disable_f16': True} |
| 1.047 | 72.32 | 310.8 | 1.647 | 13.8 | 22 | {'threads': 14, 'cpu_mask': '0x55555555', 'cpu_strict': True, 'poll': 52, 'prio': '1', 'batch': 4096, 'ubatch': 64, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'load_mode': 'mmap', 'vk_disable_f16': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.16 0.16 0.11
