# 20261203-084340_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-search-claude_throughput

**LLM SEARCH: OpenTuner's default bandit ensemble plus an LLM technique (claude, claude-opus-5-5) that proposes one configuration per turn. Prompt: <project>/LLMTune/ai_workloads/prompts/search.txt**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 25 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, n_gpu_layers, device, flash_attn, no_kv_offload, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_prefer_host_memory, vk_disable_host_visible_vidmem, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): none
- space file: none (default registry); seeds: defaults + 0
- system knobs tuned: no
- budget: test-limit none, stop-after 7200.0s, budget-s 3600s (tuning time)

## Baseline

- source: measured at the start of this run: mean of 5/5 default-config trials, 84.0 s, not in the tuning time (baseline.json)
- gen   68.95 tok/s | prompt    749.6 tok/s | TTFT  0.683 s |   14.5 ms/token | wall   16 s

## Progress

- evaluations executed: 77 ok, 71 failed/rejected, 60.2 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **1.043** (baseline = 1.000)
- changed vs default: {'threads': 6, 'cpu_mask': '0x5555', 'poll': 100, 'prio': '2', 'ubatch': 32, 'n_gpu_layers': 51, 'flash_attn': 'on', 'no_host': True, 'load_mode': 'dio', 'vk_force_mmvq': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 749.605 | 390.512 | -47.9% (worse) |
| tg_tps (tok/s, higher is better) | 68.950 | 71.903 | +4.3% (better) |
| ttft_s (s, lower is better) | 0.683 | 1.311 | +92.0% (worse) |
| tpot_ms (ms, lower is better) | 14.503 | 13.908 | -4.1% (better) |
| wall_s (s, lower is better) | 15.553 | 16.961 | +9.1% (worse) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 1.043 | 71.90 | 390.5 | 1.311 | 13.9 | 17 | {'threads': 6, 'cpu_mask': '0x5555', 'poll': 100, 'prio': '2', 'ubatch': 32, 'n_gpu_layers': 51, 'flash_attn': 'on', 'no_host': True, 'load_mode': 'dio', 'vk_force_mmvq': True} |
| 1.037 | 71.52 | 390.8 | 1.310 | 14.0 | 17 | {'threads': 6, 'cpu_mask': '0x5555', 'poll': 96, 'prio': '2', 'ubatch': 32, 'n_gpu_layers': 51, 'flash_attn': 'on', 'no_host': True, 'repack': False, 'load_mode': 'dio', 'vk_force_mmvq': True} |
| 1.001 | 69.02 | 751.7 | 0.681 | 14.5 | 14 | {'threads': 6, 'poll': 100, 'prio': '2', 'n_gpu_layers': 51, 'flash_attn': 'on', 'load_mode': 'dio', 'vk_force_mmvq': True} |
| 1.001 | 69.00 | 751.5 | 0.681 | 14.5 | 14 | {'threads': 1, 'poll': 100, 'prio': '2', 'n_gpu_layers': 51, 'flash_attn': 'on', 'load_mode': 'dio', 'vk_force_mmvq': True} |
| 1.001 | 69.00 | 750.5 | 0.682 | 14.5 | 16 | {'n_gpu_layers': 51} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.01 0.09 0.15
