# 20261204-081404_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-35pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 22 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, n_gpu_layers, flash_attn, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_disable_host_visible_vidmem, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): {'no_kv_offload': False, 'vk_prefer_host_memory': False, 'device': 'Vulkan0'}
- space file: <project>/LLMTune/ai_workloads/runs/20261204-081404_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-35pct-claude_throughput/space.json; seeds: defaults + 1
- system knobs tuned: no
- LLM restrict: claude (claude-opus-5-5), LLM call 11.3 s, 42529 tokens in, 1138 out (not in the elapsed time below; see llm_restrict.md)
- budget: test-limit none, stop-after 7200.0s, budget-s 3600s (tuning time)

## Baseline

- source: <project>/LLMTune/ai_workloads/runs/20261204-081404_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-35pct-claude_throughput/warmup/baseline.json (in-run baseline run, mean of 5 trials)
- gen   68.84 tok/s | prompt    748.8 tok/s | TTFT  0.684 s |   14.5 ms/token | wall   17 s

## Progress

- evaluations executed: 103 ok, 23 failed/rejected, 38.7 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **1.051** (baseline = 1.000)
- changed vs default: {'threads': 24, 'cpu_mask': '0xFFFF', 'cpu_strict': True, 'poll': 55, 'batch': 256, 'ubatch': 32, 'n_gpu_layers': 64, 'flash_attn': 'off', 'no_op_offload': True, 'repack': False, 'load_mode': 'dio', 'cpu_disable_fusion': True, 'vk_disable_f16': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 748.756 | 253.338 | -66.2% (worse) |
| tg_tps (tok/s, higher is better) | 68.839 | 72.315 | +5.1% (better) |
| ttft_s (s, lower is better) | 0.684 | 2.021 | +195.6% (worse) |
| tpot_ms (ms, lower is better) | 14.527 | 13.828 | -4.8% (better) |
| wall_s (s, lower is better) | 16.901 | 22.759 | +34.7% (worse) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 1.051 | 72.32 | 253.3 | 2.021 | 13.8 | 23 | {'threads': 24, 'cpu_mask': '0xFFFF', 'cpu_strict': True, 'poll': 55, 'batch': 256, 'ubatch': 32, 'n_gpu_layers': 64, 'flash_attn': 'off', 'no_op_offload': True, 'repack': False, 'load_mode': 'dio', 'cpu_disable_fusion': True, 'vk_disable_f16': True} |
| 1.050 | 72.29 | 253.0 | 2.023 | 13.8 | 23 | {'threads': 24, 'cpu_mask': '0x55555555', 'cpu_strict': True, 'poll': 55, 'batch': 256, 'ubatch': 32, 'n_gpu_layers': 64, 'flash_attn': 'off', 'no_op_offload': True, 'repack': False, 'load_mode': 'dio', 'cpu_disable_fusion': True, 'vk_disable_f16': True} |
| 1.050 | 72.28 | 253.6 | 2.019 | 13.8 | 23 | {'threads': 24, 'cpu_mask': '0x55555555', 'cpu_strict': True, 'poll': 55, 'batch': 4096, 'ubatch': 32, 'n_gpu_layers': 64, 'flash_attn': 'off', 'no_op_offload': True, 'repack': False, 'load_mode': 'dio', 'cpu_disable_fusion': True, 'vk_disable_f16': True} |
| 1.050 | 72.28 | 253.2 | 2.022 | 13.8 | 23 | {'threads': 24, 'cpu_strict': True, 'poll': 55, 'batch': 256, 'ubatch': 32, 'n_gpu_layers': 74, 'flash_attn': 'off', 'no_op_offload': True, 'repack': False, 'load_mode': 'dio', 'cpu_disable_fusion': True, 'vk_disable_f16': True} |
| 1.050 | 72.28 | 252.8 | 2.025 | 13.8 | 25 | {'cpu_mask': '0xFFFF', 'cpu_strict': True, 'poll': 55, 'batch': 128, 'ubatch': 32, 'n_gpu_layers': 64, 'flash_attn': 'off', 'no_op_offload': True, 'repack': False, 'load_mode': 'mmap+mlock', 'cpu_disable_fusion': True, 'vk_disable_f16': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.44 0.17 0.12
