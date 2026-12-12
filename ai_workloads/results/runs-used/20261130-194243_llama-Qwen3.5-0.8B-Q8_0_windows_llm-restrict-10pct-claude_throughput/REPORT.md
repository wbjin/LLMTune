# 20261130-194243_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-10pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Qwen3.5-0.8B-Q8_0.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 16 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, flash_attn, no_op_offload, no_host, load_mode, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): {'n_gpu_layers': 99, 'device': 'Vulkan0', 'no_kv_offload': False, 'vk_prefer_host_memory': False, 'vk_disable_host_visible_vidmem': False, 'vk_disable_f16': False, 'repack': True, 'cpu_tiled_mm': False, 'cpu_disable_fusion': False}
- space file: <project>/LLMTune/ai_workloads/runs/20261130-194243_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-10pct-claude_throughput/space.json; seeds: defaults + 1
- system knobs tuned: no
- LLM restrict: claude (claude-opus-5-5), LLM call 23.5 s, 12560 tokens in, 2364 out (not in the elapsed time below; see llm_restrict.md)
- budget: test-limit none, stop-after 3600.0s, budget-s 1800s (tuning time)

## Baseline

- source: <project>/LLMTune/ai_workloads/runs/20261130-194243_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-10pct-claude_throughput/warmup/baseline.json (in-run baseline run, mean of 5 trials)
- gen   97.57 tok/s | prompt   5929.7 tok/s | TTFT  0.086 s |   10.2 ms/token | wall    8 s

## Progress

- evaluations executed: 181 ok, 41 failed/rejected, 26.7 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **1.006** (baseline = 1.000)
- changed vs default: {'no_host': True, 'flash_attn': 'off', 'threads': 4, 'poll': 61, 'cpu_mask': '0x55555555', 'batch': 4096}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 5929.689 | 6176.362 | +4.2% (better) |
| tg_tps (tok/s, higher is better) | 97.574 | 98.205 | +0.6% (better) |
| ttft_s (s, lower is better) | 0.086 | 0.083 | -4.0% (better) |
| tpot_ms (ms, lower is better) | 10.249 | 10.183 | -0.6% (better) |
| wall_s (s, lower is better) | 8.341 | 8.236 | -1.3% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 1.006 | 98.20 | 6176.4 | 0.083 | 10.2 | 8 | {'no_host': True, 'flash_attn': 'off', 'threads': 4, 'poll': 61, 'cpu_mask': '0x55555555', 'batch': 4096} |
| 1.006 | 98.20 | 6155.5 | 0.083 | 10.2 | 8 | {'no_host': True, 'flash_attn': 'off', 'threads': 5, 'prio': '2', 'poll': 61, 'cpu_mask': '0x55555555', 'batch': 4096} |
| 1.006 | 98.19 | 6173.5 | 0.083 | 10.2 | 8 | {'flash_attn': 'off', 'threads': 2, 'prio': '2', 'poll': 43, 'cpu_mask': '0x5555', 'cpu_strict': True, 'batch': 4096, 'load_mode': 'dio'} |
| 1.005 | 98.11 | 6158.3 | 0.083 | 10.2 | 8 | {'no_host': True, 'flash_attn': 'off', 'threads': 2, 'poll': 43, 'cpu_mask': '0x5555', 'cpu_strict': True, 'batch': 4096, 'no_op_offload': True, 'load_mode': 'mmap'} |
| 1.005 | 98.06 | 6157.1 | 0.083 | 10.2 | 8 | {'flash_attn': 'off', 'threads': 3, 'poll': 61, 'cpu_mask': '0x55555555', 'batch': 4096} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.35 0.26 0.17
