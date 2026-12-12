# 20261204-061026_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-10pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 21 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, flash_attn, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_disable_host_visible_vidmem, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): {'vk_prefer_host_memory': False, 'no_kv_offload': False, 'n_gpu_layers': 99, 'device': 'Vulkan0'}
- space file: <project>/LLMTune/ai_workloads/runs/20261204-061026_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-10pct-claude_throughput/space.json; seeds: defaults + 1
- system knobs tuned: no
- LLM restrict: claude (claude-opus-5-5), LLM call 21.4 s, 17502 tokens in, 2207 out (not in the elapsed time below; see llm_restrict.md)
- budget: test-limit none, stop-after 7200.0s, budget-s 3600s (tuning time)

## Baseline

- source: <project>/LLMTune/ai_workloads/runs/20261204-061026_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-10pct-claude_throughput/warmup/baseline.json (in-run baseline run, mean of 5 trials)
- gen   69.08 tok/s | prompt    749.7 tok/s | TTFT  0.683 s |   14.5 ms/token | wall   17 s

## Progress

- evaluations executed: 180 ok, 29 failed/rejected, 53.8 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **1.002** (baseline = 1.000)
- changed vs default: {'threads': 6, 'poll': 52, 'prio': '2', 'ubatch': 256, 'no_host': True, 'load_mode': 'mlock'}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 749.697 | 429.649 | -42.7% (worse) |
| tg_tps (tok/s, higher is better) | 69.078 | 69.211 | +0.2% (better) |
| ttft_s (s, lower is better) | 0.683 | 1.192 | +74.5% (worse) |
| tpot_ms (ms, lower is better) | 14.476 | 14.448 | -0.2% (better) |
| wall_s (s, lower is better) | 16.864 | 18.273 | +8.4% (worse) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 1.002 | 69.21 | 429.6 | 1.192 | 14.4 | 18 | {'threads': 6, 'poll': 52, 'prio': '2', 'ubatch': 256, 'no_host': True, 'load_mode': 'mlock'} |
| 1.002 | 69.21 | 429.2 | 1.193 | 14.4 | 18 | {'threads': 6, 'poll': 52, 'prio': '2', 'ubatch': 256, 'no_host': True, 'repack': False, 'load_mode': 'mlock'} |
| 1.002 | 69.19 | 428.4 | 1.195 | 14.5 | 18 | {'threads': 6, 'cpu_mask': '0xFFFFFFFF', 'poll': 57, 'prio': '2', 'ubatch': 256, 'no_host': True, 'load_mode': 'mlock'} |
| 1.002 | 69.18 | 427.8 | 1.197 | 14.5 | 18 | {'threads': 6, 'cpu_strict': True, 'poll': 52, 'prio': '2', 'ubatch': 256, 'no_host': True, 'load_mode': 'mlock', 'cpu_disable_fusion': True} |
| 1.002 | 69.18 | 428.8 | 1.194 | 14.5 | 20 | {'threads': 6, 'cpu_strict': True, 'poll': 52, 'prio': '2', 'ubatch': 256, 'no_op_offload': True, 'no_host': True, 'load_mode': 'mmap'} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.34 0.24 0.17
