# 20261202-231045_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-20pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 20 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, flash_attn, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_disable_host_visible_vidmem, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): {'n_gpu_layers': 99, 'no_kv_offload': False, 'vk_prefer_host_memory': False, 'vk_disable_f16': False, 'device': 'Vulkan0'}
- space file: <project>/LLMTune/ai_workloads/runs/20261202-231045_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-20pct-claude_throughput/space.json; seeds: defaults + 1
- system knobs tuned: no
- LLM restrict: claude (claude-opus-5-5), LLM call 12.2 s, 16140 tokens in, 1311 out (not in the elapsed time below; see llm_restrict.md)
- budget: test-limit none, stop-after 3600.0s, budget-s 1800s (tuning time)

## Baseline

- source: <project>/LLMTune/ai_workloads/runs/20261202-231045_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-20pct-claude_throughput/warmup/baseline.json (in-run baseline run, mean of 5 trials)
- gen   69.00 tok/s | prompt    750.1 tok/s | TTFT  0.683 s |   14.5 ms/token | wall   15 s

## Progress

- evaluations executed: 93 ok, 16 failed/rejected, 23.8 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **1.002** (baseline = 1.000)
- changed vs default: {'cpu_mask': '0x55555555', 'ubatch': 256, 'load_mode': 'none'}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 750.110 | 428.445 | -42.9% (worse) |
| tg_tps (tok/s, higher is better) | 68.995 | 69.150 | +0.2% (better) |
| ttft_s (s, lower is better) | 0.683 | 1.195 | +75.1% (worse) |
| tpot_ms (ms, lower is better) | 14.494 | 14.461 | -0.2% (better) |
| wall_s (s, lower is better) | 15.461 | 16.694 | +8.0% (worse) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 1.002 | 69.15 | 428.4 | 1.195 | 14.5 | 17 | {'cpu_mask': '0x55555555', 'ubatch': 256, 'load_mode': 'none'} |
| 1.002 | 69.14 | 427.1 | 1.199 | 14.5 | 17 | {'cpu_mask': '0x55555555', 'ubatch': 256, 'repack': False, 'load_mode': 'none'} |
| 1.002 | 69.12 | 428.3 | 1.195 | 14.5 | 17 | {'threads': 31, 'cpu_mask': '0x55555555', 'ubatch': 256, 'load_mode': 'none'} |
| 1.002 | 69.12 | 429.9 | 1.191 | 14.5 | 17 | {'threads': 6, 'cpu_mask': '0x55555555', 'ubatch': 256, 'load_mode': 'none'} |
| 1.002 | 69.11 | 429.9 | 1.191 | 14.5 | 17 | {'threads': 4, 'cpu_mask': '0x55555555', 'ubatch': 256, 'load_mode': 'none'} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.06 0.17 0.16
