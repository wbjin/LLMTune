# 20261130-075315_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Qwen3.5-0.8B-Q8_0.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 24 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, n_gpu_layers, flash_attn, no_kv_offload, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_prefer_host_memory, vk_disable_host_visible_vidmem, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): {'device': 'Vulkan0'}
- space file: <project>/LLMTune/ai_workloads/runs/20261130-075315_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-claude_throughput/space.json; seeds: defaults + 0
- system knobs tuned: no
- LLM restrict: claude (claude-opus-5-5), LLM call 13.4 s, 7216 tokens in, 1128 out (not in the elapsed time below; see llm_restrict.md)
- budget: test-limit none, stop-after 3600.0s, budget-s 1800s (tuning time)

## Baseline

- source: measured at the start of this run: mean of 5/5 default-config trials, 44.8 s, not in the tuning time (baseline.json)
- gen   97.63 tok/s | prompt   5964.1 tok/s | TTFT  0.086 s |   10.2 ms/token | wall    8 s

## Progress

- evaluations executed: 89 ok, 20 failed/rejected, 29.9 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **2.139** (baseline = 1.000)
- changed vs default: {'cpu_strict': True, 'poll': 29, 'prio': '2', 'batch': 1024, 'n_gpu_layers': 78, 'flash_attn': 'off', 'no_host': True, 'load_mode': 'mlock', 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 5964.064 | 6554.116 | +9.9% (better) |
| tg_tps (tok/s, higher is better) | 97.627 | 208.842 | +113.9% (better) |
| ttft_s (s, lower is better) | 0.086 | 0.078 | -9.0% (better) |
| tpot_ms (ms, lower is better) | 10.243 | 4.788 | -53.3% (better) |
| wall_s (s, lower is better) | 8.403 | 4.653 | -44.6% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 2.139 | 208.84 | 6554.1 | 0.078 | 4.8 | 5 | {'cpu_strict': True, 'poll': 29, 'prio': '2', 'batch': 1024, 'n_gpu_layers': 78, 'flash_attn': 'off', 'no_host': True, 'load_mode': 'mlock', 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True} |
| 2.137 | 208.68 | 6587.5 | 0.078 | 4.8 | 5 | {'cpu_strict': True, 'poll': 29, 'prio': '1', 'batch': 1024, 'n_gpu_layers': 78, 'flash_attn': 'off', 'no_host': True, 'load_mode': 'mlock', 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True} |
| 2.134 | 208.37 | 1752.7 | 0.292 | 4.8 | 6 | {'cpu_strict': True, 'prio': '1', 'ubatch': 32, 'n_gpu_layers': 78, 'no_host': True, 'load_mode': 'mlock', 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True, 'vk_disable_mmvq': True} |
| 2.134 | 208.37 | 6586.3 | 0.078 | 4.8 | 5 | {'cpu_mask': '0xFFFFFFFF', 'cpu_strict': True, 'poll': 29, 'prio': '1', 'batch': 1024, 'n_gpu_layers': 78, 'flash_attn': 'off', 'no_host': True, 'load_mode': 'mlock', 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True, 'vk_disable_mmvq': True} |
| 2.132 | 208.14 | 6579.2 | 0.078 | 4.8 | 5 | {'threads': 25, 'poll': 29, 'prio': '1', 'batch': 1024, 'n_gpu_layers': 78, 'flash_attn': 'off', 'no_host': True, 'load_mode': 'mlock', 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.25 0.18 0.12
