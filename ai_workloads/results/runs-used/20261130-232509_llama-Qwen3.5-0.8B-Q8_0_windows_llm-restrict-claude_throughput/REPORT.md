# 20261130-232509_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Qwen3.5-0.8B-Q8_0.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 20 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, flash_attn, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_disable_host_visible_vidmem, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): {'n_gpu_layers': 99, 'device': 'Vulkan0', 'no_kv_offload': False, 'vk_prefer_host_memory': False, 'vk_disable_f16': False}
- space file: <project>/LLMTune/ai_workloads/runs/20261130-232509_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-claude_throughput/space.json; seeds: defaults + 0
- system knobs tuned: no
- LLM restrict: claude (claude-opus-5-5), LLM call 14.5 s, 7456 tokens in, 1425 out (not in the elapsed time below; see llm_restrict.md)
- budget: test-limit none, stop-after 3600.0s, budget-s 1800s (tuning time)

## Baseline

- source: measured at the start of this run: mean of 5/5 default-config trials, 46.2 s, not in the tuning time (baseline.json)
- gen   94.81 tok/s | prompt   6214.0 tok/s | TTFT  0.082 s |   10.5 ms/token | wall    9 s

## Progress

- evaluations executed: 260 ok, 59 failed/rejected, 29.8 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **2.221** (baseline = 1.000)
- changed vs default: {'poll': 95, 'prio': '1', 'vk_disable_host_visible_vidmem': True, 'cpu_mask': '0xFFFFFFFF', 'threads': 24, 'repack': False, 'load_mode': 'none', 'flash_attn': 'off', 'no_host': True, 'ubatch': 32, 'cpu_disable_fusion': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 6213.970 | 1772.949 | -71.5% (worse) |
| tg_tps (tok/s, higher is better) | 94.814 | 210.549 | +122.1% (better) |
| ttft_s (s, lower is better) | 0.082 | 0.289 | +250.5% (worse) |
| tpot_ms (ms, lower is better) | 10.548 | 4.749 | -55.0% (better) |
| wall_s (s, lower is better) | 8.663 | 5.722 | -33.9% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 2.221 | 210.55 | 1772.9 | 0.289 | 4.7 | 6 | {'poll': 95, 'prio': '1', 'vk_disable_host_visible_vidmem': True, 'cpu_mask': '0xFFFFFFFF', 'threads': 24, 'repack': False, 'load_mode': 'none', 'flash_attn': 'off', 'no_host': True, 'ubatch': 32, 'cpu_disable_fusion': True} |
| 2.212 | 209.69 | 1766.3 | 0.290 | 4.8 | 6 | {'poll': 95, 'prio': '1', 'vk_disable_host_visible_vidmem': True, 'cpu_strict': True, 'cpu_mask': '0xFFFFFFFF', 'vk_disable_mmvq': True, 'threads': 24, 'repack': False, 'flash_attn': 'off', 'no_host': True, 'ubatch': 32, 'cpu_disable_fusion': True} |
| 2.211 | 209.63 | 1774.5 | 0.289 | 4.8 | 6 | {'poll': 95, 'vk_disable_host_visible_vidmem': True, 'cpu_mask': '0xFFFFFFFF', 'threads': 3, 'repack': False, 'load_mode': 'none', 'flash_attn': 'off', 'no_host': True, 'ubatch': 32, 'cpu_disable_fusion': True} |
| 2.209 | 209.44 | 1773.3 | 0.289 | 4.8 | 6 | {'poll': 95, 'prio': '1', 'vk_disable_host_visible_vidmem': True, 'cpu_mask': '0xFFFFFFFF', 'vk_disable_mmvq': True, 'threads': 24, 'repack': False, 'load_mode': 'none', 'flash_attn': 'off', 'no_host': True, 'ubatch': 32, 'cpu_disable_fusion': True} |
| 2.209 | 209.42 | 1774.8 | 0.288 | 4.8 | 6 | {'poll': 95, 'prio': '1', 'vk_disable_host_visible_vidmem': True, 'cpu_mask': '0xFFFFFFFF', 'vk_disable_mmvq': True, 'threads': 24, 'load_mode': 'none', 'flash_attn': 'off', 'no_host': True, 'ubatch': 32, 'cpu_disable_fusion': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.19 0.22 0.26
