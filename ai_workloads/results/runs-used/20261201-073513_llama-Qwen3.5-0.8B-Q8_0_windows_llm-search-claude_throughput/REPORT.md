# 20261201-073513_llama-Qwen3.5-0.8B-Q8_0_windows_llm-search-claude_throughput

**LLM SEARCH: OpenTuner's default bandit ensemble plus an LLM technique (claude, claude-opus-5-5) that proposes one configuration per turn. Prompt: <project>/LLMTune/ai_workloads/prompts/search.txt**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Qwen3.5-0.8B-Q8_0.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 25 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, n_gpu_layers, device, flash_attn, no_kv_offload, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_prefer_host_memory, vk_disable_host_visible_vidmem, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): none
- space file: none (default registry); seeds: defaults + 0
- system knobs tuned: no
- budget: test-limit none, stop-after 3600.0s, budget-s 1800s (tuning time)

## Baseline

- source: measured at the start of this run: mean of 5/5 default-config trials, 44.6 s, not in the tuning time (baseline.json)
- gen   97.68 tok/s | prompt   6276.2 tok/s | TTFT  0.082 s |   10.2 ms/token | wall    8 s

## Progress

- evaluations executed: 104 ok, 14 failed/rejected, 30.2 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **2.170** (baseline = 1.000)
- changed vs default: {'cpu_mask': '0xFFFF', 'cpu_strict': True, 'poll': 19, 'ubatch': 32, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 6276.244 | 1775.073 | -71.7% (worse) |
| tg_tps (tok/s, higher is better) | 97.679 | 211.919 | +117.0% (better) |
| ttft_s (s, lower is better) | 0.082 | 0.288 | +253.6% (worse) |
| tpot_ms (ms, lower is better) | 10.238 | 4.719 | -53.9% (better) |
| wall_s (s, lower is better) | 8.358 | 6.056 | -27.5% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 2.170 | 211.92 | 1775.1 | 0.288 | 4.7 | 6 | {'cpu_mask': '0xFFFF', 'cpu_strict': True, 'poll': 19, 'ubatch': 32, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True} |
| 2.165 | 211.52 | 1771.2 | 0.289 | 4.7 | 6 | {'threads': 8, 'cpu_mask': '0xFFFF', 'cpu_strict': True, 'poll': 83, 'ubatch': 32, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True} |
| 2.163 | 211.27 | 1775.8 | 0.288 | 4.7 | 6 | {'cpu_mask': '0xFFFF', 'cpu_strict': True, 'poll': 0, 'ubatch': 32, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True} |
| 2.162 | 211.17 | 1776.4 | 0.288 | 4.7 | 6 | {'threads': 8, 'cpu_mask': '0xFFFF', 'cpu_strict': True, 'poll': 83, 'ubatch': 32, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'load_mode': 'mmap', 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True} |
| 2.162 | 211.16 | 1771.7 | 0.289 | 4.7 | 6 | {'threads': 8, 'cpu_mask': '0xFFFF', 'cpu_strict': True, 'poll': 83, 'ubatch': 32, 'flash_attn': 'off', 'no_op_offload': True, 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.25 0.19 0.15
