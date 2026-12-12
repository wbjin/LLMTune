# 20261203-195621_llama-Qwen3.5-4B-Q4_K_M_windows_llm-restrict-50pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Qwen3.5-4B-Q4_K_M.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 19 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, n_gpu_layers, flash_attn, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_disable_f16, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq
- pinned (every evaluation): {'vk_disable_host_visible_vidmem': True, 'no_kv_offload': False, 'vk_prefer_host_memory': False, 'vk_force_mmvq': False, 'vk_disable_fusion': False, 'device': 'Vulkan0'}
- space file: <project>/LLMTune/ai_workloads/runs/20261203-195621_llama-Qwen3.5-4B-Q4_K_M_windows_llm-restrict-50pct-claude_throughput/space.json; seeds: defaults + 1
- system knobs tuned: no
- LLM restrict: claude (claude-opus-5-5), LLM call 20.0 s, 38592 tokens in, 2108 out (not in the elapsed time below; see llm_restrict.md)
- budget: test-limit none, stop-after 3600.0s, budget-s 1800s (tuning time)

## Baseline

- source: <project>/LLMTune/ai_workloads/runs/20261203-195621_llama-Qwen3.5-4B-Q4_K_M_windows_llm-restrict-50pct-claude_throughput/warmup/baseline.json (in-run baseline run, mean of 5 trials)
- gen   37.55 tok/s | prompt   1479.0 tok/s | TTFT  0.346 s |   26.6 ms/token | wall   22 s

## Progress

- evaluations executed: 72 ok, 8 failed/rejected, 14.7 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **2.200** (baseline = 1.000)
- changed vs default: {'vk_disable_host_visible_vidmem': True, 'cpu_tiled_mm': True, 'poll': 76, 'n_gpu_layers': 74, 'batch': 1024, 'threads': 9, 'vk_disable_mmvq': True, 'ubatch': 256, 'cpu_disable_fusion': True, 'prio': '1', 'vk_disable_f16': True, 'flash_attn': 'off', 'cpu_mask': '0x5555'}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 1479.010 | 1446.088 | -2.2% (worse) |
| tg_tps (tok/s, higher is better) | 37.547 | 82.595 | +120.0% (better) |
| ttft_s (s, lower is better) | 0.346 | 0.354 | +2.3% (worse) |
| tpot_ms (ms, lower is better) | 26.633 | 12.107 | -54.5% (better) |
| wall_s (s, lower is better) | 21.814 | 12.523 | -42.6% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 2.200 | 82.59 | 1446.1 | 0.354 | 12.1 | 13 | {'vk_disable_host_visible_vidmem': True, 'cpu_tiled_mm': True, 'poll': 76, 'n_gpu_layers': 74, 'batch': 1024, 'threads': 9, 'vk_disable_mmvq': True, 'ubatch': 256, 'cpu_disable_fusion': True, 'prio': '1', 'vk_disable_f16': True, 'flash_attn': 'off', 'cpu_mask': '0x5555'} |
| 2.199 | 82.58 | 1445.4 | 0.354 | 12.1 | 13 | {'vk_disable_host_visible_vidmem': True, 'poll': 76, 'n_gpu_layers': 74, 'batch': 1024, 'threads': 14, 'vk_disable_mmvq': True, 'ubatch': 256, 'cpu_disable_fusion': True, 'prio': '1', 'vk_disable_f16': True, 'flash_attn': 'off', 'cpu_mask': '0x5555'} |
| 2.199 | 82.56 | 1441.8 | 0.355 | 12.1 | 13 | {'vk_disable_host_visible_vidmem': True, 'cpu_tiled_mm': True, 'poll': 62, 'n_gpu_layers': 93, 'batch': 1024, 'threads': 9, 'vk_disable_mmvq': True, 'no_host': True, 'ubatch': 256, 'cpu_disable_fusion': True, 'prio': '1', 'vk_disable_f16': True, 'flash_attn': 'off', 'cpu_mask': '0x5555'} |
| 2.199 | 82.56 | 1439.6 | 0.356 | 12.1 | 13 | {'vk_disable_host_visible_vidmem': True, 'cpu_tiled_mm': True, 'poll': 76, 'n_gpu_layers': 91, 'batch': 1024, 'threads': 7, 'vk_disable_mmvq': True, 'ubatch': 256, 'cpu_disable_fusion': True, 'prio': '1', 'vk_disable_f16': True, 'flash_attn': 'off', 'cpu_mask': '0x5555'} |
| 2.199 | 82.55 | 1444.9 | 0.354 | 12.1 | 11 | {'vk_disable_host_visible_vidmem': True, 'cpu_tiled_mm': True, 'poll': 76, 'n_gpu_layers': 74, 'load_mode': 'none', 'batch': 1024, 'threads': 9, 'vk_disable_mmvq': True, 'ubatch': 256, 'cpu_disable_fusion': True, 'prio': '1', 'vk_disable_f16': True, 'flash_attn': 'off', 'cpu_strict': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.16 0.12 0.09
