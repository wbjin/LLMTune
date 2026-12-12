# 20261204-030425_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-10pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 21 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, flash_attn, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_disable_host_visible_vidmem, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): {'n_gpu_layers': 99, 'vk_prefer_host_memory': False, 'no_kv_offload': False, 'device': 'Vulkan0'}
- space file: <project>/LLMTune/ai_workloads/runs/20261204-030425_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-10pct-claude_throughput/space.json; seeds: defaults + 1
- system knobs tuned: no
- LLM restrict: claude (claude-opus-5-5), LLM call 12.9 s, 19563 tokens in, 1266 out (not in the elapsed time below; see llm_restrict.md)
- budget: test-limit none, stop-after 7200.0s, budget-s 3600s (tuning time)

## Baseline

- source: <project>/LLMTune/ai_workloads/runs/20261204-030425_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-10pct-claude_throughput/warmup/baseline.json (in-run baseline run, mean of 5 trials)
- gen   68.04 tok/s | prompt    748.3 tok/s | TTFT  0.684 s |   14.7 ms/token | wall   17 s

## Progress

- evaluations executed: 148 ok, 16 failed/rejected, 53.1 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **1.063** (baseline = 1.000)
- changed vs default: {'threads': 27, 'cpu_mask': '0x55555555', 'cpu_strict': True, 'batch': 1024, 'ubatch': 64, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'load_mode': 'mmap+mlock'}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 748.335 | 303.591 | -59.4% (worse) |
| tg_tps (tok/s, higher is better) | 68.036 | 72.320 | +6.3% (better) |
| ttft_s (s, lower is better) | 0.684 | 1.686 | +146.5% (worse) |
| tpot_ms (ms, lower is better) | 14.701 | 13.827 | -5.9% (better) |
| wall_s (s, lower is better) | 17.141 | 22.655 | +32.2% (worse) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 1.063 | 72.32 | 303.6 | 1.686 | 13.8 | 23 | {'threads': 27, 'cpu_mask': '0x55555555', 'cpu_strict': True, 'batch': 1024, 'ubatch': 64, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'load_mode': 'mmap+mlock'} |
| 1.063 | 72.31 | 303.9 | 1.685 | 13.8 | 21 | {'threads': 27, 'cpu_mask': '0x55555555', 'cpu_strict': True, 'poll': 67, 'batch': 1024, 'ubatch': 64, 'flash_attn': 'off', 'no_host': True, 'load_mode': 'none'} |
| 1.063 | 72.30 | 303.1 | 1.689 | 13.8 | 23 | {'threads': 27, 'cpu_mask': '0x55555555', 'batch': 1024, 'ubatch': 64, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'load_mode': 'mmap+mlock'} |
| 1.063 | 72.30 | 302.6 | 1.692 | 13.8 | 23 | {'threads': 27, 'cpu_mask': '0x55555555', 'batch': 1024, 'ubatch': 64, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'load_mode': 'mmap+mlock', 'cpu_disable_fusion': True} |
| 1.063 | 72.30 | 302.4 | 1.693 | 13.8 | 23 | {'threads': 27, 'cpu_mask': '0x55555555', 'cpu_strict': True, 'batch': 1024, 'ubatch': 64, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'repack': False, 'load_mode': 'mmap+mlock'} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.43 0.50 0.29
