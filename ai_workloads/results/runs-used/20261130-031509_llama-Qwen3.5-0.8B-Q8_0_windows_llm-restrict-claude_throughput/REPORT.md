# 20261130-031509_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Qwen3.5-0.8B-Q8_0.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 22 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, n_gpu_layers, flash_attn, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_disable_host_visible_vidmem, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): {'no_kv_offload': False, 'vk_prefer_host_memory': False, 'device': 'Vulkan0'}
- space file: <project>/LLMTune/ai_workloads/runs/20261130-031509_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-claude_throughput/space.json; seeds: defaults + 0
- system knobs tuned: no
- LLM restrict: claude (claude-opus-5-5), LLM call 12.7 s, 7095 tokens in, 1011 out (not in the elapsed time below; see llm_restrict.md)
- budget: test-limit none, stop-after 3600.0s, budget-s 1800s (tuning time)

## Baseline

- source: measured at the start of this run: mean of 5/5 default-config trials, 44.4 s, not in the tuning time (baseline.json)
- gen   97.68 tok/s | prompt   6275.0 tok/s | TTFT  0.082 s |   10.2 ms/token | wall    8 s

## Progress

- evaluations executed: 271 ok, 52 failed/rejected, 29.9 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **2.163** (baseline = 1.000)
- changed vs default: {'poll': 4, 'ubatch': 32, 'no_host': True, 'n_gpu_layers': 43, 'threads': 30, 'prio': '2', 'load_mode': 'mlock', 'flash_attn': 'off', 'vk_disable_host_visible_vidmem': True, 'cpu_strict': True, 'repack': False, 'batch': 32}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 6275.036 | 1658.792 | -73.6% (worse) |
| tg_tps (tok/s, higher is better) | 97.677 | 211.324 | +116.3% (better) |
| ttft_s (s, lower is better) | 0.082 | 0.309 | +278.3% (worse) |
| tpot_ms (ms, lower is better) | 10.238 | 4.732 | -53.8% (better) |
| wall_s (s, lower is better) | 8.330 | 5.949 | -28.6% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 2.163 | 211.32 | 1658.8 | 0.309 | 4.7 | 6 | {'poll': 4, 'ubatch': 32, 'no_host': True, 'n_gpu_layers': 43, 'threads': 30, 'prio': '2', 'load_mode': 'mlock', 'flash_attn': 'off', 'vk_disable_host_visible_vidmem': True, 'cpu_strict': True, 'repack': False, 'batch': 32} |
| 2.163 | 211.29 | 1709.6 | 0.299 | 4.7 | 6 | {'poll': 15, 'ubatch': 32, 'no_host': True, 'n_gpu_layers': 93, 'threads': 30, 'prio': '2', 'load_mode': 'mlock', 'flash_attn': 'off', 'vk_disable_host_visible_vidmem': True, 'repack': False, 'batch': 32} |
| 2.162 | 211.15 | 1706.0 | 0.300 | 4.7 | 6 | {'poll': 15, 'ubatch': 32, 'no_host': True, 'n_gpu_layers': 93, 'threads': 21, 'load_mode': 'mlock', 'flash_attn': 'off', 'vk_disable_host_visible_vidmem': True, 'repack': False, 'batch': 32, 'cpu_tiled_mm': True} |
| 2.161 | 211.03 | 1705.4 | 0.300 | 4.7 | 6 | {'poll': 86, 'ubatch': 32, 'no_host': True, 'n_gpu_layers': 93, 'threads': 21, 'load_mode': 'mlock', 'flash_attn': 'off', 'vk_disable_host_visible_vidmem': True, 'batch': 32, 'cpu_tiled_mm': True} |
| 2.160 | 210.95 | 1695.4 | 0.302 | 4.7 | 6 | {'poll': 4, 'ubatch': 32, 'no_host': True, 'n_gpu_layers': 43, 'threads': 30, 'prio': '2', 'load_mode': 'none', 'flash_attn': 'off', 'vk_disable_host_visible_vidmem': True, 'cpu_strict': True, 'repack': False, 'batch': 32} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.40 0.20 0.16
