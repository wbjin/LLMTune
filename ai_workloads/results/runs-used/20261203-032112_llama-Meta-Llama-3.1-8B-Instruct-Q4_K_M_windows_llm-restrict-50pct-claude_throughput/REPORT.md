# 20261203-032112_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-50pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 20 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, flash_attn, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_disable_host_visible_vidmem, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_force_mmvq
- pinned (every evaluation): {'n_gpu_layers': 99, 'no_kv_offload': False, 'vk_prefer_host_memory': False, 'device': 'Vulkan0', 'vk_disable_mmvq': False}
- space file: <project>/LLMTune/ai_workloads/runs/20261203-032112_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-50pct-claude_throughput/space.json; seeds: defaults + 1
- system knobs tuned: no
- LLM restrict: claude (claude-opus-5-5), LLM call 13.7 s, 36144 tokens in, 1514 out (not in the elapsed time below; see llm_restrict.md)
- budget: test-limit none, stop-after 3600.0s, budget-s 1800s (tuning time)

## Baseline

- source: <project>/LLMTune/ai_workloads/runs/20261203-032112_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-50pct-claude_throughput/warmup/baseline.json (in-run baseline run, mean of 5 trials)
- gen   68.99 tok/s | prompt    749.9 tok/s | TTFT  0.683 s |   14.5 ms/token | wall   15 s

## Progress

- evaluations executed: 50 ok, 0 failed/rejected, 14.7 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **1.039** (baseline = 1.000)
- changed vs default: {'no_host': True, 'flash_attn': 'off', 'vk_force_mmvq': True, 'load_mode': 'mmap', 'threads': 14, 'vk_disable_async': True, 'prio': '2', 'poll': 17, 'vk_disable_f16': True, 'ubatch': 64, 'batch': 4096}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 749.947 | 310.898 | -58.5% (worse) |
| tg_tps (tok/s, higher is better) | 68.987 | 71.659 | +3.9% (better) |
| ttft_s (s, lower is better) | 0.683 | 1.647 | +141.2% (worse) |
| tpot_ms (ms, lower is better) | 14.496 | 13.955 | -3.7% (better) |
| wall_s (s, lower is better) | 15.461 | 20.490 | +32.5% (worse) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 1.039 | 71.66 | 310.9 | 1.647 | 14.0 | 20 | {'no_host': True, 'flash_attn': 'off', 'vk_force_mmvq': True, 'load_mode': 'mmap', 'threads': 14, 'vk_disable_async': True, 'prio': '2', 'poll': 17, 'vk_disable_f16': True, 'ubatch': 64, 'batch': 4096} |
| 1.039 | 71.66 | 308.9 | 1.658 | 14.0 | 21 | {'flash_attn': 'off', 'vk_force_mmvq': True, 'load_mode': 'mmap', 'threads': 18, 'vk_disable_async': True, 'prio': '2', 'poll': 80, 'vk_disable_f16': True, 'ubatch': 64, 'cpu_mask': '0xFFFFFFFF', 'repack': False, 'batch': 1024} |
| 1.039 | 71.65 | 310.1 | 1.651 | 14.0 | 20 | {'flash_attn': 'off', 'vk_force_mmvq': True, 'load_mode': 'mmap', 'threads': 18, 'vk_disable_async': True, 'prio': '2', 'poll': 100, 'vk_disable_f16': True, 'ubatch': 64, 'cpu_mask': '0xFFFF', 'batch': 1024} |
| 1.038 | 71.63 | 310.2 | 1.650 | 14.0 | 20 | {'no_host': True, 'flash_attn': 'off', 'vk_force_mmvq': True, 'load_mode': 'mmap', 'threads': 14, 'vk_disable_async': True, 'prio': '2', 'poll': 17, 'vk_disable_f16': True, 'ubatch': 64, 'cpu_strict': True, 'batch': 1024} |
| 1.038 | 71.62 | 310.8 | 1.647 | 14.0 | 20 | {'no_host': True, 'flash_attn': 'off', 'vk_force_mmvq': True, 'load_mode': 'mmap', 'threads': 14, 'vk_disable_async': True, 'prio': '2', 'poll': 17, 'vk_disable_f16': True, 'ubatch': 64, 'batch': 1024} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.17 0.13 0.14
