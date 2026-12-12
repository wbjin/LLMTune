# 20261202-234227_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-search-claude_throughput

**LLM SEARCH: OpenTuner's default bandit ensemble plus an LLM technique (claude, claude-opus-5-5) that proposes one configuration per turn. Prompt: <project>/LLMTune/ai_workloads/prompts/search.txt**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 25 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, n_gpu_layers, device, flash_attn, no_kv_offload, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_prefer_host_memory, vk_disable_host_visible_vidmem, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): none
- space file: none (default registry); seeds: defaults + 0
- system knobs tuned: no
- budget: test-limit none, stop-after 3600.0s, budget-s 1800s (tuning time)

## Baseline

- source: measured at the start of this run: mean of 5/5 default-config trials, 83.6 s, not in the tuning time (baseline.json)
- gen   68.98 tok/s | prompt    750.1 tok/s | TTFT  0.683 s |   14.5 ms/token | wall   15 s

## Progress

- evaluations executed: 42 ok, 29 failed/rejected, 30.7 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **1.001** (baseline = 1.000)
- changed vs default: nothing

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 750.076 | 748.955 | -0.1% (worse) |
| tg_tps (tok/s, higher is better) | 68.984 | 69.025 | +0.1% (better) |
| ttft_s (s, lower is better) | 0.683 | 0.684 | +0.1% (worse) |
| tpot_ms (ms, lower is better) | 14.496 | 14.488 | -0.1% (better) |
| wall_s (s, lower is better) | 15.462 | 15.430 | -0.2% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 1.001 | 69.02 | 749.0 | 0.684 | 14.5 | 15 | defaults |
| 1.000 | 69.00 | 750.5 | 0.682 | 14.5 | 14 | {'threads': 8, 'cpu_mask': '0xFFFF', 'cpu_strict': True, 'poll': 100, 'prio': '2', 'flash_attn': 'on', 'load_mode': 'mlock'} |
| 1.000 | 68.98 | 752.8 | 0.680 | 14.5 | 14 | {'poll': 100, 'prio': '2', 'flash_attn': 'on', 'load_mode': 'mlock'} |
| 1.000 | 68.98 | 750.9 | 0.682 | 14.5 | 14 | {'threads': 14, 'no_op_offload': True, 'load_mode': 'mlock'} |
| 1.000 | 68.98 | 751.4 | 0.681 | 14.5 | 14 | {'threads': 8, 'cpu_mask': '0xFFFF', 'cpu_strict': True, 'poll': 100, 'prio': '2', 'batch': 512, 'flash_attn': 'on', 'no_op_offload': True, 'load_mode': 'mlock'} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.03 0.10 0.14
