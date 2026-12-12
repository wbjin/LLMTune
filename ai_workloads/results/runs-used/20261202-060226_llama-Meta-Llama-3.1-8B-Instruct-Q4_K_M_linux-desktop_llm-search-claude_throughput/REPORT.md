# 20261202-060226_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_linux-desktop_llm-search-claude_throughput

**LLM SEARCH: OpenTuner's default bandit ensemble plus an LLM technique (claude, claude-opus-5-5) that proposes one configuration per turn. Prompt: /home/USER/cloud/School/CSE592/final_project/LLMTune/ai_workloads/prompts/search.txt**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 23 knobs: threads, cpu_mask, cpu_strict, poll, batch, ubatch, n_gpu_layers, device, flash_attn, no_kv_offload, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_disable_host_visible_vidmem, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): none
- space file: none (default registry); seeds: defaults + 0
- system knobs tuned: no
- budget: test-limit none, stop-after 3600.0s, budget-s 1800s (tuning time)

## Baseline

- source: measured at the start of this run: mean of 5/5 default-config trials, 64.8 s, not in the tuning time (baseline.json)
- gen   77.52 tok/s | prompt   1055.2 tok/s | TTFT  0.485 s |   12.9 ms/token | wall   12 s

## Progress

- evaluations executed: 85 ok, 30 failed/rejected, 30.3 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **1.017** (baseline = 1.000)
- changed vs default: {'threads': 18, 'cpu_strict': True, 'poll': 0, 'batch': 256, 'ubatch': 128, 'flash_attn': 'on', 'no_op_offload': True, 'repack': False, 'load_mode': 'dio', 'cpu_tiled_mm': True, 'cpu_disable_fusion': True, 'vk_disable_f16': True, 'vk_disable_mmvq': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 1055.217 | 478.310 | -54.7% (worse) |
| tg_tps (tok/s, higher is better) | 77.521 | 78.849 | +1.7% (better) |
| ttft_s (s, lower is better) | 0.485 | 1.070 | +120.6% (worse) |
| tpot_ms (ms, lower is better) | 12.900 | 12.682 | -1.7% (better) |
| wall_s (s, lower is better) | 12.228 | 15.535 | +27.0% (worse) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 1.017 | 78.85 | 478.3 | 1.070 | 12.7 | 16 | {'threads': 18, 'cpu_strict': True, 'poll': 0, 'batch': 256, 'ubatch': 128, 'flash_attn': 'on', 'no_op_offload': True, 'repack': False, 'load_mode': 'dio', 'cpu_tiled_mm': True, 'cpu_disable_fusion': True, 'vk_disable_f16': True, 'vk_disable_mmvq': True} |
| 1.017 | 78.84 | 476.7 | 1.074 | 12.7 | 16 | {'threads': 18, 'cpu_strict': True, 'poll': 0, 'batch': 128, 'ubatch': 128, 'flash_attn': 'on', 'no_op_offload': True, 'no_host': True, 'repack': False, 'load_mode': 'dio', 'cpu_tiled_mm': True, 'cpu_disable_fusion': True, 'vk_disable_f16': True, 'vk_disable_mmvq': True} |
| 1.017 | 78.83 | 477.4 | 1.073 | 12.7 | 16 | {'threads': 12, 'cpu_strict': True, 'poll': 0, 'batch': 128, 'ubatch': 128, 'flash_attn': 'on', 'no_op_offload': True, 'repack': False, 'load_mode': 'dio', 'cpu_tiled_mm': True, 'cpu_disable_fusion': True, 'vk_disable_f16': True, 'vk_disable_mmvq': True} |
| 1.017 | 78.83 | 478.8 | 1.069 | 12.7 | 16 | {'threads': 18, 'cpu_mask': '0xFF', 'cpu_strict': True, 'poll': 0, 'batch': 256, 'ubatch': 128, 'flash_attn': 'on', 'no_op_offload': True, 'repack': False, 'load_mode': 'dio', 'cpu_disable_fusion': True, 'vk_disable_f16': True, 'vk_disable_mmvq': True} |
| 1.017 | 78.83 | 477.6 | 1.072 | 12.7 | 16 | {'threads': 1, 'cpu_mask': '0xFF', 'cpu_strict': True, 'poll': 0, 'batch': 128, 'ubatch': 128, 'flash_attn': 'on', 'no_op_offload': True, 'repack': False, 'load_mode': 'dio', 'cpu_disable_fusion': True, 'vk_disable_f16': True, 'vk_disable_mmvq': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.65 0.79 0.86
