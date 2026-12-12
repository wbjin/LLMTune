# 20261203-014726_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-20pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 21 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, flash_attn, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_disable_host_visible_vidmem, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): {'n_gpu_layers': 99, 'no_kv_offload': False, 'vk_prefer_host_memory': False, 'device': 'Vulkan0'}
- space file: <project>/LLMTune/ai_workloads/runs/20261203-014726_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-20pct-claude_throughput/space.json; seeds: defaults + 1
- system knobs tuned: no
- LLM restrict: claude (claude-opus-5-5), LLM call 19.8 s, 22840 tokens in, 2103 out (not in the elapsed time below; see llm_restrict.md)
- budget: test-limit none, stop-after 3600.0s, budget-s 1800s (tuning time)

## Baseline

- source: <project>/LLMTune/ai_workloads/runs/20261203-014726_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-20pct-claude_throughput/warmup/baseline.json (in-run baseline run, mean of 5 trials)
- gen   69.00 tok/s | prompt    749.8 tok/s | TTFT  0.683 s |   14.5 ms/token | wall   15 s

## Progress

- evaluations executed: 76 ok, 2 failed/rejected, 23.7 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **1.048** (baseline = 1.000)
- changed vs default: {'threads': 19, 'cpu_mask': '0x5555', 'poll': 5, 'ubatch': 64, 'flash_attn': 'off', 'no_host': True, 'load_mode': 'mlock'}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 749.772 | 303.059 | -59.6% (worse) |
| tg_tps (tok/s, higher is better) | 68.997 | 72.343 | +4.8% (better) |
| ttft_s (s, lower is better) | 0.683 | 1.689 | +147.4% (worse) |
| tpot_ms (ms, lower is better) | 14.493 | 13.823 | -4.6% (better) |
| wall_s (s, lower is better) | 15.468 | 19.099 | +23.5% (worse) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 1.048 | 72.34 | 303.1 | 1.689 | 13.8 | 19 | {'threads': 19, 'cpu_mask': '0x5555', 'poll': 5, 'ubatch': 64, 'flash_attn': 'off', 'no_host': True, 'load_mode': 'mlock'} |
| 1.048 | 72.34 | 303.2 | 1.689 | 13.8 | 19 | {'threads': 19, 'cpu_mask': '0x5555', 'poll': 88, 'ubatch': 64, 'flash_attn': 'off', 'no_host': True, 'load_mode': 'mlock'} |
| 1.048 | 72.33 | 301.6 | 1.698 | 13.8 | 19 | {'threads': 19, 'cpu_mask': '0xFFFFFFFF', 'poll': 88, 'ubatch': 64, 'flash_attn': 'off', 'no_host': True, 'load_mode': 'mlock', 'cpu_disable_fusion': True} |
| 1.048 | 72.33 | 312.1 | 1.640 | 13.8 | 19 | {'threads': 19, 'poll': 88, 'ubatch': 64, 'flash_attn': 'off', 'load_mode': 'mlock', 'cpu_disable_fusion': True, 'vk_disable_f16': True} |
| 1.048 | 72.33 | 310.6 | 1.648 | 13.8 | 20 | {'threads': 19, 'poll': 88, 'ubatch': 64, 'flash_attn': 'off', 'cpu_disable_fusion': True, 'vk_disable_f16': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 1.54 0.48 0.22
