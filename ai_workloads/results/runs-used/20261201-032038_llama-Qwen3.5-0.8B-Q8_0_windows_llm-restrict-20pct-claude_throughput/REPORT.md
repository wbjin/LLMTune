# 20261201-032038_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Qwen3.5-0.8B-Q8_0.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 20 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, flash_attn, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): {'vk_disable_host_visible_vidmem': True, 'no_kv_offload': False, 'vk_prefer_host_memory': False, 'n_gpu_layers': 99, 'device': 'Vulkan0'}
- space file: <project>/LLMTune/ai_workloads/runs/20261201-032038_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20pct-claude_throughput/space.json; seeds: defaults + 1
- system knobs tuned: no
- LLM restrict: claude (claude-opus-5-5), LLM call 18.0 s, 23273 tokens in, 1939 out (not in the elapsed time below; see llm_restrict.md)
- budget: test-limit none, stop-after 3600.0s, budget-s 1800s (tuning time)

## Baseline

- source: <project>/LLMTune/ai_workloads/runs/20261201-032038_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20pct-claude_throughput/warmup/baseline.json (in-run baseline run, mean of 5 trials)
- gen   97.61 tok/s | prompt   6293.8 tok/s | TTFT  0.081 s |   10.2 ms/token | wall    8 s

## Progress

- evaluations executed: 241 ok, 86 failed/rejected, 23.7 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **2.180** (baseline = 1.000)
- changed vs default: {'vk_disable_host_visible_vidmem': True, 'threads': 32, 'cpu_mask': '0xFFFFFFFF', 'cpu_strict': True, 'poll': 13, 'prio': '1', 'batch': 32, 'ubatch': 32, 'flash_attn': 'off', 'no_host': True, 'cpu_disable_fusion': True, 'vk_disable_f16': True, 'vk_disable_mmvq': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 6293.788 | 1730.647 | -72.5% (worse) |
| tg_tps (tok/s, higher is better) | 97.608 | 212.821 | +118.0% (better) |
| ttft_s (s, lower is better) | 0.081 | 0.296 | +263.7% (worse) |
| tpot_ms (ms, lower is better) | 10.245 | 4.699 | -54.1% (better) |
| wall_s (s, lower is better) | 8.359 | 6.024 | -27.9% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 2.180 | 212.82 | 1730.6 | 0.296 | 4.7 | 6 | {'vk_disable_host_visible_vidmem': True, 'threads': 32, 'cpu_mask': '0xFFFFFFFF', 'cpu_strict': True, 'poll': 13, 'prio': '1', 'batch': 32, 'ubatch': 32, 'flash_attn': 'off', 'no_host': True, 'cpu_disable_fusion': True, 'vk_disable_f16': True, 'vk_disable_mmvq': True} |
| 2.176 | 212.41 | 1726.4 | 0.297 | 4.7 | 6 | {'vk_disable_host_visible_vidmem': True, 'threads': 32, 'cpu_mask': '0xFFFFFFFF', 'cpu_strict': True, 'poll': 13, 'batch': 32, 'ubatch': 32, 'flash_attn': 'off', 'no_host': True, 'cpu_disable_fusion': True, 'vk_disable_f16': True, 'vk_disable_mmvq': True} |
| 2.175 | 212.34 | 1725.0 | 0.297 | 4.7 | 6 | {'vk_disable_host_visible_vidmem': True, 'threads': 32, 'cpu_mask': '0xFFFFFFFF', 'poll': 70, 'batch': 32, 'ubatch': 32, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'cpu_tiled_mm': True, 'cpu_disable_fusion': True, 'vk_disable_f16': True, 'vk_disable_mmvq': True} |
| 2.173 | 212.08 | 1729.2 | 0.296 | 4.7 | 6 | {'vk_disable_host_visible_vidmem': True, 'threads': 7, 'cpu_mask': '0xFFFFFFFF', 'cpu_strict': True, 'poll': 13, 'batch': 32, 'ubatch': 32, 'flash_attn': 'off', 'no_host': True, 'cpu_disable_fusion': True, 'vk_disable_f16': True, 'vk_disable_mmvq': True} |
| 2.173 | 212.06 | 1793.2 | 0.286 | 4.7 | 6 | {'vk_disable_host_visible_vidmem': True, 'threads': 32, 'cpu_mask': '0xFFFFFFFF', 'cpu_strict': True, 'poll': 2, 'batch': 4096, 'ubatch': 32, 'flash_attn': 'off', 'cpu_tiled_mm': True, 'cpu_disable_fusion': True, 'vk_disable_f16': True, 'vk_disable_mmvq': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.12 0.12 0.13
