# 20261202-053109_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_linux-desktop_llm-restrict-20pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 20 knobs: threads, cpu_mask, cpu_strict, poll, batch, ubatch, flash_attn, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_disable_host_visible_vidmem, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): {'n_gpu_layers': 99, 'no_kv_offload': False, 'device': 'Vulkan0'}
- space file: /home/USER/cloud/School/CSE592/final_project/LLMTune/ai_workloads/runs/20261202-053109_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_linux-desktop_llm-restrict-20pct-claude_throughput/space.json; seeds: defaults + 1
- system knobs tuned: no
- LLM restrict: claude (claude-opus-5-5), LLM call 10.4 s, 24004 tokens in, 1067 out (not in the elapsed time below; see llm_restrict.md)
- budget: test-limit none, stop-after 3600.0s, budget-s 1800s (tuning time)

## Baseline

- source: /home/USER/cloud/School/CSE592/final_project/LLMTune/ai_workloads/runs/20261202-053109_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_linux-desktop_llm-restrict-20pct-claude_throughput/warmup/baseline.json (in-run baseline run, mean of 5 trials)
- gen   77.48 tok/s | prompt   1055.9 tok/s | TTFT  0.485 s |   12.9 ms/token | wall   12 s

## Progress

- evaluations executed: 113 ok, 27 failed/rejected, 23.9 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **1.017** (baseline = 1.000)
- changed vs default: {'threads': 28, 'cpu_mask': '0xFFFF', 'poll': 71, 'batch': 1024, 'no_host': True, 'load_mode': 'dio', 'cpu_tiled_mm': True, 'cpu_disable_fusion': True, 'vk_disable_f16': True, 'vk_disable_mmvq': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 1055.887 | 1037.821 | -1.7% (worse) |
| tg_tps (tok/s, higher is better) | 77.476 | 78.772 | +1.7% (better) |
| ttft_s (s, lower is better) | 0.485 | 0.493 | +1.7% (worse) |
| tpot_ms (ms, lower is better) | 12.907 | 12.695 | -1.6% (better) |
| wall_s (s, lower is better) | 12.221 | 12.090 | -1.1% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 1.017 | 78.77 | 1037.8 | 0.493 | 12.7 | 12 | {'threads': 28, 'cpu_mask': '0xFFFF', 'poll': 71, 'batch': 1024, 'no_host': True, 'load_mode': 'dio', 'cpu_tiled_mm': True, 'cpu_disable_fusion': True, 'vk_disable_f16': True, 'vk_disable_mmvq': True} |
| 1.017 | 78.77 | 1036.5 | 0.494 | 12.7 | 12 | {'threads': 28, 'cpu_mask': '0xFFFF', 'poll': 71, 'batch': 1024, 'no_op_offload': True, 'no_host': True, 'load_mode': 'dio', 'cpu_tiled_mm': True, 'vk_disable_f16': True, 'vk_disable_mmvq': True} |
| 1.017 | 78.77 | 1037.8 | 0.493 | 12.7 | 12 | {'threads': 28, 'cpu_mask': '0xFFFF', 'poll': 71, 'batch': 1024, 'no_host': True, 'load_mode': 'dio', 'cpu_tiled_mm': True, 'vk_disable_f16': True, 'vk_disable_mmvq': True} |
| 1.017 | 78.76 | 1037.2 | 0.494 | 12.7 | 12 | {'threads': 25, 'cpu_mask': '0xFFFF', 'poll': 92, 'batch': 1024, 'no_host': True, 'load_mode': 'dio', 'cpu_tiled_mm': True, 'cpu_disable_fusion': True, 'vk_disable_f16': True, 'vk_disable_mmvq': True} |
| 1.017 | 78.76 | 1038.2 | 0.493 | 12.7 | 12 | {'threads': 6, 'cpu_mask': '0xFFFF', 'cpu_strict': True, 'poll': 71, 'batch': 1024, 'no_op_offload': True, 'no_host': True, 'load_mode': 'dio', 'cpu_tiled_mm': True, 'vk_disable_f16': True, 'vk_disable_mmvq': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 5.81 2.67 1.53
