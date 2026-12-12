# 20261203-152651_llama-Qwen3.5-4B-Q4_K_M_windows_llm-restrict-10pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Qwen3.5-4B-Q4_K_M.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 21 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, flash_attn, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_disable_host_visible_vidmem, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): {'n_gpu_layers': 99, 'no_kv_offload': False, 'vk_prefer_host_memory': False, 'device': 'Vulkan0'}
- space file: <project>/LLMTune/ai_workloads/runs/20261203-152651_llama-Qwen3.5-4B-Q4_K_M_windows_llm-restrict-10pct-claude_throughput/space.json; seeds: defaults + 1
- system knobs tuned: no
- LLM restrict: claude (claude-opus-5-5), LLM call 14.8 s, 12872 tokens in, 1498 out (not in the elapsed time below; see llm_restrict.md)
- budget: test-limit none, stop-after 3600.0s, budget-s 1800s (tuning time)

## Baseline

- source: <project>/LLMTune/ai_workloads/runs/20261203-152651_llama-Qwen3.5-4B-Q4_K_M_windows_llm-restrict-10pct-claude_throughput/warmup/baseline.json (in-run baseline run, mean of 5 trials)
- gen   37.49 tok/s | prompt   1480.4 tok/s | TTFT  0.346 s |   26.7 ms/token | wall   22 s

## Progress

- evaluations executed: 100 ok, 19 failed/rejected, 26.5 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **2.213** (baseline = 1.000)
- changed vs default: {'threads': 20, 'batch': 4096, 'ubatch': 64, 'no_op_offload': True, 'repack': False, 'load_mode': 'mmap+mlock', 'cpu_tiled_mm': True, 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_mmvq': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 1480.365 | 836.862 | -43.5% (worse) |
| tg_tps (tok/s, higher is better) | 37.490 | 82.981 | +121.3% (better) |
| ttft_s (s, lower is better) | 0.346 | 0.612 | +76.9% (worse) |
| tpot_ms (ms, lower is better) | 26.674 | 12.051 | -54.8% (better) |
| wall_s (s, lower is better) | 22.005 | 14.079 | -36.0% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 2.213 | 82.98 | 836.9 | 0.612 | 12.1 | 14 | {'threads': 20, 'batch': 4096, 'ubatch': 64, 'no_op_offload': True, 'repack': False, 'load_mode': 'mmap+mlock', 'cpu_tiled_mm': True, 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_mmvq': True} |
| 2.213 | 82.98 | 829.3 | 0.617 | 12.1 | 14 | {'threads': 20, 'prio': '2', 'batch': 4096, 'ubatch': 64, 'no_op_offload': True, 'no_host': True, 'repack': False, 'load_mode': 'mmap', 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_mmvq': True} |
| 2.212 | 82.91 | 837.2 | 0.612 | 12.1 | 14 | {'threads': 20, 'batch': 4096, 'ubatch': 64, 'no_op_offload': True, 'repack': False, 'load_mode': 'mmap+mlock', 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_mmvq': True} |
| 2.211 | 82.91 | 830.5 | 0.617 | 12.1 | 14 | {'threads': 20, 'batch': 4096, 'ubatch': 64, 'repack': False, 'load_mode': 'mmap+mlock', 'cpu_tiled_mm': True, 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_mmvq': True} |
| 2.211 | 82.90 | 831.3 | 0.616 | 12.1 | 14 | {'threads': 20, 'batch': 4096, 'ubatch': 64, 'no_op_offload': True, 'no_host': True, 'repack': False, 'load_mode': 'mmap+mlock', 'cpu_tiled_mm': True, 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_mmvq': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.14 0.10 0.09
