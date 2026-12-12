# 20261201-035131_llama-Qwen3.5-0.8B-Q8_0_windows_llm-search-claude_throughput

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

- source: measured at the start of this run: mean of 5/5 default-config trials, 44.7 s, not in the tuning time (baseline.json)
- gen   97.76 tok/s | prompt   6293.2 tok/s | TTFT  0.081 s |   10.2 ms/token | wall    8 s

## Progress

- evaluations executed: 84 ok, 15 failed/rejected, 30.5 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **2.151** (baseline = 1.000)
- changed vs default: {'threads': 4, 'cpu_strict': True, 'poll': 91, 'prio': '1', 'ubatch': 32, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'load_mode': 'none', 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 6293.213 | 1776.369 | -71.8% (worse) |
| tg_tps (tok/s, higher is better) | 97.759 | 210.328 | +115.1% (better) |
| ttft_s (s, lower is better) | 0.081 | 0.288 | +254.3% (worse) |
| tpot_ms (ms, lower is better) | 10.229 | 4.754 | -53.5% (better) |
| wall_s (s, lower is better) | 8.391 | 5.723 | -31.8% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 2.151 | 210.33 | 1776.4 | 0.288 | 4.8 | 6 | {'threads': 4, 'cpu_strict': True, 'poll': 91, 'prio': '1', 'ubatch': 32, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'load_mode': 'none', 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True} |
| 2.147 | 209.86 | 6515.5 | 0.079 | 4.8 | 5 | {'threads': 15, 'cpu_strict': True, 'poll': 91, 'prio': '1', 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'load_mode': 'none', 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True} |
| 2.140 | 209.23 | 6506.3 | 0.079 | 4.8 | 4 | {'threads': 15, 'cpu_strict': True, 'poll': 91, 'prio': '2', 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'load_mode': 'none', 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True} |
| 2.138 | 208.97 | 6521.4 | 0.079 | 4.8 | 5 | {'threads': 15, 'cpu_strict': True, 'poll': 100, 'prio': '1', 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'load_mode': 'none', 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True} |
| 2.137 | 208.86 | 6510.1 | 0.079 | 4.8 | 5 | {'threads': 15, 'cpu_strict': True, 'poll': 91, 'prio': '2', 'n_gpu_layers': 88, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'load_mode': 'mmap', 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.21 0.21 0.14
