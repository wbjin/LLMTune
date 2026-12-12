# 20261130-051840_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Qwen3.5-0.8B-Q8_0.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 20 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, flash_attn, no_op_offload, no_host, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_disable_host_visible_vidmem, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): {'n_gpu_layers': 99, 'no_kv_offload': False, 'vk_prefer_host_memory': False, 'device': 'Vulkan0', 'repack': True}
- space file: <project>/LLMTune/ai_workloads/runs/20261130-051840_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-claude_throughput/space.json; seeds: defaults + 0
- system knobs tuned: no
- LLM restrict: claude (claude-opus-5-5), LLM call 15.4 s, 7457 tokens in, 1385 out (not in the elapsed time below; see llm_restrict.md)
- budget: test-limit none, stop-after 3600.0s, budget-s 1800s (tuning time)

## Baseline

- source: measured at the start of this run: mean of 5/5 default-config trials, 45.0 s, not in the tuning time (baseline.json)
- gen   97.92 tok/s | prompt   5953.3 tok/s | TTFT  0.086 s |   10.2 ms/token | wall    8 s

## Progress

- evaluations executed: 265 ok, 47 failed/rejected, 29.8 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **2.175** (baseline = 1.000)
- changed vs default: {'vk_disable_mmvq': True, 'cpu_strict': True, 'no_host': True, 'flash_attn': 'off', 'batch': 1024, 'threads': 32, 'ubatch': 32, 'poll': 13, 'prio': '2', 'cpu_mask': '0xFFFFFFFF', 'vk_disable_host_visible_vidmem': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 5953.282 | 1780.164 | -70.1% (worse) |
| tg_tps (tok/s, higher is better) | 97.921 | 213.026 | +117.5% (better) |
| ttft_s (s, lower is better) | 0.086 | 0.288 | +234.4% (worse) |
| tpot_ms (ms, lower is better) | 10.212 | 4.694 | -54.0% (better) |
| wall_s (s, lower is better) | 8.422 | 5.969 | -29.1% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 2.175 | 213.03 | 1780.2 | 0.288 | 4.7 | 6 | {'vk_disable_mmvq': True, 'cpu_strict': True, 'no_host': True, 'flash_attn': 'off', 'batch': 1024, 'threads': 32, 'ubatch': 32, 'poll': 13, 'prio': '2', 'cpu_mask': '0xFFFFFFFF', 'vk_disable_host_visible_vidmem': True} |
| 2.174 | 212.86 | 1773.8 | 0.289 | 4.7 | 6 | {'vk_disable_mmvq': True, 'cpu_strict': True, 'flash_attn': 'off', 'batch': 1024, 'threads': 32, 'ubatch': 32, 'poll': 13, 'prio': '2', 'cpu_mask': '0xFFFFFFFF', 'vk_disable_host_visible_vidmem': True} |
| 2.172 | 212.72 | 1777.6 | 0.288 | 4.7 | 6 | {'vk_disable_mmvq': True, 'cpu_strict': True, 'flash_attn': 'off', 'batch': 1024, 'threads': 32, 'load_mode': 'mmap+mlock', 'ubatch': 32, 'poll': 13, 'prio': '2', 'cpu_mask': '0xFFFFFFFF', 'vk_disable_host_visible_vidmem': True} |
| 2.171 | 212.61 | 1776.6 | 0.288 | 4.7 | 6 | {'vk_disable_mmvq': True, 'cpu_strict': True, 'flash_attn': 'off', 'batch': 1024, 'threads': 27, 'load_mode': 'mmap+mlock', 'ubatch': 32, 'poll': 13, 'prio': '2', 'cpu_mask': '0xFFFFFFFF', 'vk_disable_host_visible_vidmem': True} |
| 2.168 | 212.30 | 1779.8 | 0.288 | 4.7 | 6 | {'cpu_strict': True, 'flash_attn': 'off', 'batch': 1024, 'threads': 32, 'load_mode': 'mmap+mlock', 'ubatch': 32, 'cpu_disable_fusion': True, 'poll': 13, 'cpu_mask': '0xFFFFFFFF', 'vk_disable_host_visible_vidmem': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.53 0.23 0.12
