# 20261202-223856_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-0pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 22 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, device, flash_attn, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_disable_host_visible_vidmem, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): {'n_gpu_layers': 99, 'no_kv_offload': False, 'vk_prefer_host_memory': False}
- space file: <project>/LLMTune/ai_workloads/runs/20261202-223856_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-0pct-claude_throughput/space.json; seeds: defaults + 0
- system knobs tuned: no
- LLM restrict: claude (claude-opus-5-5), LLM call 13.8 s, 7465 tokens in, 1435 out (not in the elapsed time below; see llm_restrict.md)
- budget: test-limit none, stop-after 3600.0s, budget-s 1800s (tuning time)

## Baseline

- source: measured at the start of this run: mean of 5/5 default-config trials, 86.8 s, not in the tuning time (baseline.json)
- gen   66.80 tok/s | prompt    736.3 tok/s | TTFT  0.695 s |   15.0 ms/token | wall   16 s

## Progress

- evaluations executed: 111 ok, 47 failed/rejected, 30.1 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **1.083** (baseline = 1.000)
- changed vs default: {'cpu_strict': True, 'cpu_disable_fusion': True, 'ubatch': 64, 'load_mode': 'mmap+mlock', 'cpu_mask': '0xFFFF', 'flash_attn': 'off', 'threads': 14, 'poll': 56, 'vk_disable_f16': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 736.323 | 312.154 | -57.6% (worse) |
| tg_tps (tok/s, higher is better) | 66.800 | 72.329 | +8.3% (better) |
| ttft_s (s, lower is better) | 0.695 | 1.640 | +135.9% (worse) |
| tpot_ms (ms, lower is better) | 14.970 | 13.826 | -7.6% (better) |
| wall_s (s, lower is better) | 16.038 | 20.549 | +28.1% (worse) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 1.083 | 72.33 | 312.2 | 1.640 | 13.8 | 21 | {'cpu_strict': True, 'cpu_disable_fusion': True, 'ubatch': 64, 'load_mode': 'mmap+mlock', 'cpu_mask': '0xFFFF', 'flash_attn': 'off', 'threads': 14, 'poll': 56, 'vk_disable_f16': True} |
| 1.083 | 72.32 | 312.3 | 1.640 | 13.8 | 19 | {'cpu_strict': True, 'cpu_disable_fusion': True, 'ubatch': 64, 'load_mode': 'dio', 'cpu_mask': '0xFFFF', 'flash_attn': 'off', 'threads': 14, 'poll': 56, 'vk_disable_f16': True} |
| 1.082 | 72.28 | 441.7 | 1.159 | 13.8 | 18 | {'cpu_strict': True, 'cpu_disable_fusion': True, 'ubatch': 32, 'load_mode': 'mmap+mlock', 'cpu_mask': '0xFFFF', 'flash_attn': 'off', 'threads': 14, 'poll': 56, 'vk_disable_f16': True} |
| 1.069 | 71.42 | 384.7 | 1.331 | 14.0 | 17 | {'repack': False, 'ubatch': 32, 'load_mode': 'mlock', 'no_op_offload': True, 'flash_attn': 'on', 'threads': 21, 'cpu_tiled_mm': True, 'vk_force_mmvq': True, 'poll': 83, 'prio': '1', 'batch': 32} |
| 1.068 | 71.35 | 313.3 | 1.634 | 14.0 | 21 | {'cpu_strict': True, 'cpu_disable_fusion': True, 'ubatch': 64, 'load_mode': 'mmap+mlock', 'cpu_mask': '0xFFFF', 'flash_attn': 'off', 'threads': 14, 'poll': 56, 'vk_disable_mmvq': True, 'vk_disable_f16': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.13 0.20 0.19
