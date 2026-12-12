# 20261130-041655_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-gemini_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Qwen3.5-0.8B-Q8_0.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 20 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, flash_attn, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_disable_host_visible_vidmem, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): {'device': 'Vulkan0', 'n_gpu_layers': 99, 'vk_prefer_host_memory': False, 'no_kv_offload': False, 'vk_disable_f16': False}
- space file: <project>/LLMTune/ai_workloads/runs/20261130-041655_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-gemini_throughput/space.json; seeds: defaults + 0
- system knobs tuned: no
- LLM restrict: gemini (gemini-3.6-flash), LLM call 58.1 s, 4573 tokens in, 2118 out (not in the elapsed time below; see llm_restrict.md)
- budget: test-limit none, stop-after 3600.0s, budget-s 1800s (tuning time)

## Baseline

- source: measured at the start of this run: mean of 5/5 default-config trials, 44.7 s, not in the tuning time (baseline.json)
- gen   97.59 tok/s | prompt   5948.4 tok/s | TTFT  0.086 s |   10.2 ms/token | wall    8 s

## Progress

- evaluations executed: 297 ok, 68 failed/rejected, 29.1 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **2.156** (baseline = 1.000)
- changed vs default: {'threads': 5, 'cpu_mask': '0xFFFFFFFF', 'cpu_strict': True, 'poll': 71, 'batch': 1024, 'ubatch': 256, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 5948.396 | 5876.461 | -1.2% (worse) |
| tg_tps (tok/s, higher is better) | 97.595 | 210.368 | +115.6% (better) |
| ttft_s (s, lower is better) | 0.086 | 0.087 | +1.2% (worse) |
| tpot_ms (ms, lower is better) | 10.247 | 4.754 | -53.6% (better) |
| wall_s (s, lower is better) | 8.391 | 4.781 | -43.0% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 2.156 | 210.37 | 5876.5 | 0.087 | 4.8 | 5 | {'threads': 5, 'cpu_mask': '0xFFFFFFFF', 'cpu_strict': True, 'poll': 71, 'batch': 1024, 'ubatch': 256, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True} |
| 2.155 | 210.28 | 5847.0 | 0.088 | 4.8 | 5 | {'flash_attn': 'off', 'cpu_mask': '0x55555555', 'repack': False, 'cpu_strict': True, 'no_host': True, 'cpu_tiled_mm': True, 'threads': 11, 'poll': 33, 'load_mode': 'none', 'prio': '2', 'batch': 256, 'vk_disable_host_visible_vidmem': True, 'ubatch': 256} |
| 2.153 | 210.10 | 5851.3 | 0.088 | 4.8 | 4 | {'flash_attn': 'off', 'cpu_mask': '0x55555555', 'repack': False, 'cpu_strict': True, 'no_host': True, 'cpu_tiled_mm': True, 'no_op_offload': True, 'threads': 11, 'poll': 33, 'load_mode': 'none', 'batch': 256, 'vk_disable_host_visible_vidmem': True, 'ubatch': 256} |
| 2.150 | 209.87 | 5855.3 | 0.087 | 4.8 | 5 | {'threads': 7, 'cpu_mask': '0xFFFFFFFF', 'cpu_strict': True, 'poll': 69, 'batch': 1024, 'ubatch': 256, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True} |
| 2.149 | 209.75 | 5877.4 | 0.087 | 4.8 | 5 | {'flash_attn': 'off', 'cpu_mask': '0x55555555', 'repack': False, 'cpu_strict': True, 'cpu_tiled_mm': True, 'threads': 11, 'poll': 28, 'load_mode': 'none', 'prio': '2', 'batch': 256, 'vk_disable_host_visible_vidmem': True, 'ubatch': 256} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.09 0.07 0.10
