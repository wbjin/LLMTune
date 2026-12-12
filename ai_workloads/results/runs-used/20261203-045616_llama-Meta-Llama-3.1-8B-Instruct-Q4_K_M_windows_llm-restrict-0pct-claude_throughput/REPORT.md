# 20261203-045616_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-0pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 23 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, n_gpu_layers, device, flash_attn, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_disable_host_visible_vidmem, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): {'vk_prefer_host_memory': False, 'no_kv_offload': False}
- space file: <project>/LLMTune/ai_workloads/runs/20261203-045616_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-0pct-claude_throughput/space.json; seeds: defaults + 0
- system knobs tuned: no
- LLM restrict: claude (claude-opus-5-5), LLM call 19.5 s, 7104 tokens in, 2140 out (not in the elapsed time below; see llm_restrict.md)
- budget: test-limit none, stop-after 3600.0s, budget-s 1800s (tuning time)

## Baseline

- source: measured at the start of this run: mean of 5/5 default-config trials, 83.5 s, not in the tuning time (baseline.json)
- gen   68.98 tok/s | prompt    749.9 tok/s | TTFT  0.683 s |   14.5 ms/token | wall   15 s

## Progress

- evaluations executed: 82 ok, 11 failed/rejected, 29.8 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **1.049** (baseline = 1.000)
- changed vs default: {'threads': 19, 'cpu_mask': '0xFFFFFFFF', 'cpu_strict': True, 'poll': 0, 'prio': '1', 'batch': 1024, 'ubatch': 64, 'n_gpu_layers': 33, 'flash_attn': 'off', 'load_mode': 'mmap+mlock', 'cpu_tiled_mm': True, 'vk_disable_f16': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 749.856 | 311.437 | -58.5% (worse) |
| tg_tps (tok/s, higher is better) | 68.981 | 72.330 | +4.9% (better) |
| ttft_s (s, lower is better) | 0.683 | 1.644 | +140.8% (worse) |
| tpot_ms (ms, lower is better) | 14.497 | 13.825 | -4.6% (better) |
| wall_s (s, lower is better) | 15.455 | 20.516 | +32.7% (worse) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 1.049 | 72.33 | 311.4 | 1.644 | 13.8 | 21 | {'threads': 19, 'cpu_mask': '0xFFFFFFFF', 'cpu_strict': True, 'poll': 0, 'prio': '1', 'batch': 1024, 'ubatch': 64, 'n_gpu_layers': 33, 'flash_attn': 'off', 'load_mode': 'mmap+mlock', 'cpu_tiled_mm': True, 'vk_disable_f16': True} |
| 1.049 | 72.33 | 311.9 | 1.641 | 13.8 | 21 | {'threads': 19, 'poll': 0, 'prio': '1', 'batch': 1024, 'ubatch': 64, 'n_gpu_layers': 33, 'flash_attn': 'off', 'load_mode': 'mmap+mlock', 'cpu_tiled_mm': True, 'vk_disable_f16': True} |
| 1.048 | 72.32 | 310.8 | 1.647 | 13.8 | 20 | {'threads': 9, 'poll': 0, 'prio': '1', 'batch': 1024, 'ubatch': 64, 'n_gpu_layers': 33, 'flash_attn': 'off', 'cpu_tiled_mm': True, 'vk_disable_f16': True} |
| 1.048 | 72.32 | 312.0 | 1.641 | 13.8 | 21 | {'threads': 19, 'cpu_strict': True, 'poll': 0, 'prio': '1', 'batch': 1024, 'ubatch': 64, 'n_gpu_layers': 33, 'flash_attn': 'off', 'load_mode': 'mmap+mlock', 'cpu_tiled_mm': True, 'vk_disable_f16': True} |
| 1.048 | 72.32 | 302.9 | 1.690 | 13.8 | 21 | {'threads': 19, 'poll': 0, 'prio': '1', 'batch': 1024, 'ubatch': 64, 'n_gpu_layers': 33, 'flash_attn': 'off', 'load_mode': 'mmap+mlock', 'cpu_tiled_mm': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.15 0.15 0.13
