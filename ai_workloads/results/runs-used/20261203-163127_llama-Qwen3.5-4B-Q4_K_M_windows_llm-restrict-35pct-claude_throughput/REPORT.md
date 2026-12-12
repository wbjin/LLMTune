# 20261203-163127_llama-Qwen3.5-4B-Q4_K_M_windows_llm-restrict-35pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Qwen3.5-4B-Q4_K_M.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 20 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, flash_attn, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): {'vk_disable_host_visible_vidmem': True, 'vk_prefer_host_memory': False, 'n_gpu_layers': 99, 'no_kv_offload': False, 'device': 'Vulkan0'}
- space file: <project>/LLMTune/ai_workloads/runs/20261203-163127_llama-Qwen3.5-4B-Q4_K_M_windows_llm-restrict-35pct-claude_throughput/space.json; seeds: defaults + 1
- system knobs tuned: no
- LLM restrict: claude (claude-opus-5-5), LLM call 17.2 s, 26253 tokens in, 1684 out (not in the elapsed time below; see llm_restrict.md)
- budget: test-limit none, stop-after 3600.0s, budget-s 1800s (tuning time)

## Baseline

- source: <project>/LLMTune/ai_workloads/runs/20261203-163127_llama-Qwen3.5-4B-Q4_K_M_windows_llm-restrict-35pct-claude_throughput/warmup/baseline.json (in-run baseline run, mean of 5 trials)
- gen   37.35 tok/s | prompt   1480.3 tok/s | TTFT  0.346 s |   26.8 ms/token | wall   22 s

## Progress

- evaluations executed: 79 ok, 18 failed/rejected, 18.8 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **2.209** (baseline = 1.000)
- changed vs default: {'vk_disable_host_visible_vidmem': True, 'threads': 18, 'poll': 92, 'ubatch': 64, 'no_op_offload': True, 'repack': False, 'load_mode': 'mmap+mlock', 'cpu_tiled_mm': True, 'cpu_disable_fusion': True, 'vk_disable_f16': True, 'vk_disable_mmvq': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 1480.344 | 867.217 | -41.4% (worse) |
| tg_tps (tok/s, higher is better) | 37.350 | 82.489 | +120.9% (better) |
| ttft_s (s, lower is better) | 0.346 | 0.590 | +70.7% (worse) |
| tpot_ms (ms, lower is better) | 26.774 | 12.123 | -54.7% (better) |
| wall_s (s, lower is better) | 22.041 | 14.113 | -36.0% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 2.209 | 82.49 | 867.2 | 0.590 | 12.1 | 14 | {'vk_disable_host_visible_vidmem': True, 'threads': 18, 'poll': 92, 'ubatch': 64, 'no_op_offload': True, 'repack': False, 'load_mode': 'mmap+mlock', 'cpu_tiled_mm': True, 'cpu_disable_fusion': True, 'vk_disable_f16': True, 'vk_disable_mmvq': True} |
| 2.206 | 82.39 | 858.2 | 0.597 | 12.1 | 14 | {'vk_disable_host_visible_vidmem': True, 'poll': 77, 'ubatch': 64, 'no_op_offload': True, 'load_mode': 'mmap+mlock', 'cpu_tiled_mm': True, 'vk_disable_f16': True, 'vk_disable_mmvq': True} |
| 2.206 | 82.38 | 861.8 | 0.594 | 12.1 | 13 | {'vk_disable_host_visible_vidmem': True, 'threads': 18, 'poll': 92, 'prio': '2', 'ubatch': 64, 'no_op_offload': True, 'repack': False, 'load_mode': 'mlock', 'cpu_tiled_mm': True, 'cpu_disable_fusion': True, 'vk_disable_f16': True, 'vk_disable_mmvq': True} |
| 2.205 | 82.37 | 855.3 | 0.599 | 12.1 | 14 | {'vk_disable_host_visible_vidmem': True, 'poll': 92, 'ubatch': 64, 'repack': False, 'load_mode': 'mmap+mlock', 'cpu_tiled_mm': True, 'vk_disable_f16': True, 'vk_disable_mmvq': True} |
| 2.204 | 82.33 | 858.3 | 0.597 | 12.1 | 14 | {'vk_disable_host_visible_vidmem': True, 'threads': 30, 'poll': 92, 'ubatch': 64, 'no_op_offload': True, 'repack': False, 'load_mode': 'mmap+mlock', 'cpu_tiled_mm': True, 'cpu_disable_fusion': True, 'vk_disable_f16': True, 'vk_disable_mmvq': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.20 0.08 0.06
