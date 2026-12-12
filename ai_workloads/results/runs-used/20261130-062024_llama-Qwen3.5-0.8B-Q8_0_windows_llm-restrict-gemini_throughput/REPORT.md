# 20261130-062024_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-gemini_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Qwen3.5-0.8B-Q8_0.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 20 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, flash_attn, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_disable_host_visible_vidmem, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): {'device': 'Vulkan0', 'n_gpu_layers': 99, 'no_kv_offload': False, 'vk_prefer_host_memory': False, 'vk_disable_f16': False}
- space file: <project>/LLMTune/ai_workloads/runs/20261130-062024_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-gemini_throughput/space.json; seeds: defaults + 0
- system knobs tuned: no
- LLM restrict: gemini (gemini-3.6-flash), LLM call 136.5 s, 4801 tokens in, 2030 out (not in the elapsed time below; see llm_restrict.md)
- budget: test-limit none, stop-after 3600.0s, budget-s 1800s (tuning time)

## Baseline

- source: measured at the start of this run: mean of 5/5 default-config trials, 44.5 s, not in the tuning time (baseline.json)
- gen   97.76 tok/s | prompt   5955.2 tok/s | TTFT  0.086 s |   10.2 ms/token | wall    8 s

## Progress

- evaluations executed: 266 ok, 28 failed/rejected, 27.8 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **2.178** (baseline = 1.000)
- changed vs default: {'flash_attn': 'off', 'poll': 78, 'prio': '2', 'cpu_disable_fusion': True, 'repack': False, 'cpu_mask': '0xFFFFFFFF', 'ubatch': 32, 'batch': 32, 'no_host': True, 'vk_disable_mmvq': True, 'threads': 15, 'vk_disable_host_visible_vidmem': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 5955.222 | 1707.562 | -71.3% (worse) |
| tg_tps (tok/s, higher is better) | 97.763 | 212.949 | +117.8% (better) |
| ttft_s (s, lower is better) | 0.086 | 0.300 | +248.8% (worse) |
| tpot_ms (ms, lower is better) | 10.229 | 4.696 | -54.1% (better) |
| wall_s (s, lower is better) | 8.348 | 5.978 | -28.4% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 2.178 | 212.95 | 1707.6 | 0.300 | 4.7 | 6 | {'flash_attn': 'off', 'poll': 78, 'prio': '2', 'cpu_disable_fusion': True, 'repack': False, 'cpu_mask': '0xFFFFFFFF', 'ubatch': 32, 'batch': 32, 'no_host': True, 'vk_disable_mmvq': True, 'threads': 15, 'vk_disable_host_visible_vidmem': True} |
| 2.176 | 212.70 | 1711.3 | 0.299 | 4.7 | 6 | {'flash_attn': 'off', 'poll': 78, 'prio': '2', 'cpu_disable_fusion': True, 'repack': False, 'cpu_mask': '0xFFFFFFFF', 'ubatch': 32, 'batch': 32, 'no_host': True, 'threads': 15, 'vk_disable_host_visible_vidmem': True} |
| 2.174 | 212.57 | 1780.3 | 0.288 | 4.7 | 6 | {'flash_attn': 'off', 'poll': 78, 'prio': '2', 'cpu_disable_fusion': True, 'repack': False, 'cpu_mask': '0x5555', 'ubatch': 32, 'batch': 1024, 'no_host': True, 'threads': 15, 'vk_disable_host_visible_vidmem': True} |
| 2.172 | 212.32 | 1771.7 | 0.289 | 4.7 | 6 | {'flash_attn': 'off', 'poll': 78, 'prio': '2', 'cpu_disable_fusion': True, 'cpu_mask': '0xFFFFFFFF', 'ubatch': 32, 'no_host': True, 'threads': 15, 'vk_disable_host_visible_vidmem': True} |
| 2.171 | 212.29 | 1776.9 | 0.288 | 4.7 | 6 | {'flash_attn': 'off', 'poll': 78, 'prio': '2', 'cpu_disable_fusion': True, 'repack': False, 'cpu_mask': '0xFFFFFFFF', 'ubatch': 32, 'batch': 1024, 'no_host': True, 'threads': 15, 'vk_disable_host_visible_vidmem': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.27 0.26 0.17
