# 20261203-021910_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-search-claude_throughput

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

- source: measured at the start of this run: mean of 5/5 default-config trials, 83.5 s, not in the tuning time (baseline.json)
- gen   68.99 tok/s | prompt    749.8 tok/s | TTFT  0.683 s |   14.5 ms/token | wall   15 s

## Progress

- evaluations executed: 54 ok, 22 failed/rejected, 30.3 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **1.041** (baseline = 1.000)
- changed vs default: {'threads': 4, 'cpu_mask': '0x5555', 'cpu_strict': True, 'poll': 0, 'prio': '1', 'batch': 32, 'ubatch': 32, 'n_gpu_layers': 33, 'flash_attn': 'on', 'no_host': True, 'load_mode': 'mlock'}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 749.811 | 384.389 | -48.7% (worse) |
| tg_tps (tok/s, higher is better) | 68.990 | 71.843 | +4.1% (better) |
| ttft_s (s, lower is better) | 0.683 | 1.332 | +95.1% (worse) |
| tpot_ms (ms, lower is better) | 14.495 | 13.919 | -4.0% (better) |
| wall_s (s, lower is better) | 15.464 | 17.137 | +10.8% (worse) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 1.041 | 71.84 | 384.4 | 1.332 | 13.9 | 17 | {'threads': 4, 'cpu_mask': '0x5555', 'cpu_strict': True, 'poll': 0, 'prio': '1', 'batch': 32, 'ubatch': 32, 'n_gpu_layers': 33, 'flash_attn': 'on', 'no_host': True, 'load_mode': 'mlock'} |
| 1.041 | 71.84 | 387.6 | 1.321 | 13.9 | 17 | {'threads': 4, 'cpu_mask': '0x5555', 'cpu_strict': True, 'poll': 0, 'prio': '1', 'batch': 64, 'ubatch': 32, 'n_gpu_layers': 33, 'flash_attn': 'on', 'no_host': True, 'load_mode': 'mlock'} |
| 1.041 | 71.79 | 384.4 | 1.332 | 13.9 | 17 | {'threads': 4, 'cpu_mask': '0x5555', 'cpu_strict': True, 'poll': 0, 'prio': '1', 'batch': 32, 'ubatch': 32, 'n_gpu_layers': 33, 'flash_attn': 'on', 'load_mode': 'mlock'} |
| 1.040 | 71.77 | 384.6 | 1.331 | 13.9 | 17 | {'threads': 6, 'cpu_mask': '0x5555', 'cpu_strict': True, 'poll': 0, 'prio': '2', 'batch': 32, 'ubatch': 32, 'n_gpu_layers': 33, 'flash_attn': 'on', 'no_host': True, 'load_mode': 'mlock'} |
| 1.039 | 71.66 | 329.8 | 1.552 | 14.0 | 18 | {'threads': 4, 'cpu_mask': '0xFFFF', 'cpu_strict': True, 'poll': 0, 'prio': '1', 'batch': 256, 'ubatch': 64, 'n_gpu_layers': 33, 'flash_attn': 'on', 'load_mode': 'mlock'} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.25 0.12 0.11
