# 20261203-035254_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-20+50pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 19 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, flash_attn, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_disable_host_visible_vidmem, vk_disable_f16, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): {'n_gpu_layers': 99, 'device': 'Vulkan0', 'no_kv_offload': False, 'vk_prefer_host_memory': False, 'vk_disable_fusion': False, 'vk_disable_graph_optimize': False}
- space file: <project>/LLMTune/ai_workloads/runs/20261203-035254_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-20+50pct-claude_throughput/space_2.json; seeds: defaults + 1
- system knobs tuned: no
- LLM restrict: claude (claude-opus-5-5), LLM call 19.4 s, 45922 tokens in, 2198 out (not in the elapsed time below; see llm_restrict.md)
- budget: test-limit none, stop-after 3600.0s, budget-s 1800s (tuning time)

## Baseline

- source: <project>/LLMTune/ai_workloads/runs/20261203-035254_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-20+50pct-claude_throughput/warmup/baseline.json (in-run baseline run, mean of 5 trials)
- gen   68.99 tok/s | prompt    749.7 tok/s | TTFT  0.683 s |   14.5 ms/token | wall   15 s

## Progress

- evaluations executed: 47 ok, 9 failed/rejected, 14.7 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **1.048** (baseline = 1.000)
- changed vs default: {'threads': 24, 'cpu_mask': '0x55555555', 'poll': 6, 'batch': 1024, 'ubatch': 64, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'load_mode': 'mmap+mlock', 'cpu_disable_fusion': True, 'vk_disable_f16': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 749.668 | 311.683 | -58.4% (worse) |
| tg_tps (tok/s, higher is better) | 68.994 | 72.339 | +4.8% (better) |
| ttft_s (s, lower is better) | 0.683 | 1.643 | +140.5% (worse) |
| tpot_ms (ms, lower is better) | 14.494 | 13.824 | -4.6% (better) |
| wall_s (s, lower is better) | 15.480 | 20.506 | +32.5% (worse) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 1.048 | 72.34 | 311.7 | 1.643 | 13.8 | 21 | {'threads': 24, 'cpu_mask': '0x55555555', 'poll': 6, 'batch': 1024, 'ubatch': 64, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'load_mode': 'mmap+mlock', 'cpu_disable_fusion': True, 'vk_disable_f16': True} |
| 1.048 | 72.34 | 311.1 | 1.646 | 13.8 | 21 | {'threads': 24, 'cpu_mask': '0x55555555', 'poll': 6, 'batch': 1024, 'ubatch': 64, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'repack': False, 'load_mode': 'mmap+mlock', 'cpu_disable_fusion': True, 'vk_disable_f16': True} |
| 1.048 | 72.33 | 311.3 | 1.645 | 13.8 | 21 | {'threads': 24, 'cpu_mask': '0x55555555', 'poll': 6, 'batch': 128, 'ubatch': 64, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'load_mode': 'mmap+mlock', 'cpu_disable_fusion': True, 'vk_disable_f16': True} |
| 1.048 | 72.33 | 311.5 | 1.644 | 13.8 | 21 | {'threads': 18, 'cpu_mask': '0x55555555', 'poll': 6, 'batch': 1024, 'ubatch': 64, 'flash_attn': 'off', 'no_op_offload': True, 'load_mode': 'mmap+mlock', 'cpu_disable_fusion': True, 'vk_disable_f16': True} |
| 1.048 | 72.33 | 311.6 | 1.643 | 13.8 | 20 | {'threads': 24, 'cpu_mask': '0x55555555', 'cpu_strict': True, 'poll': 98, 'batch': 128, 'ubatch': 64, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'repack': False, 'load_mode': 'mmap+mlock', 'cpu_disable_fusion': True, 'vk_disable_f16': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.28 0.21 0.18
