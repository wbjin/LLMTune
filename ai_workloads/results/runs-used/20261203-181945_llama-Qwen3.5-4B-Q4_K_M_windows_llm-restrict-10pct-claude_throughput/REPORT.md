# 20261203-181945_llama-Qwen3.5-4B-Q4_K_M_windows_llm-restrict-10pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Qwen3.5-4B-Q4_K_M.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 22 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, n_gpu_layers, flash_attn, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_disable_host_visible_vidmem, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): {'vk_prefer_host_memory': False, 'no_kv_offload': False, 'device': 'Vulkan0'}
- space file: <project>/LLMTune/ai_workloads/runs/20261203-181945_llama-Qwen3.5-4B-Q4_K_M_windows_llm-restrict-10pct-claude_throughput/space.json; seeds: defaults + 1
- system knobs tuned: no
- LLM restrict: claude (claude-opus-5-5), LLM call 17.5 s, 12193 tokens in, 1781 out (not in the elapsed time below; see llm_restrict.md)
- budget: test-limit none, stop-after 3600.0s, budget-s 1800s (tuning time)

## Baseline

- source: <project>/LLMTune/ai_workloads/runs/20261203-181945_llama-Qwen3.5-4B-Q4_K_M_windows_llm-restrict-10pct-claude_throughput/warmup/baseline.json (in-run baseline run, mean of 5 trials)
- gen   37.30 tok/s | prompt   1479.1 tok/s | TTFT  0.346 s |   26.8 ms/token | wall   22 s

## Progress

- evaluations executed: 115 ok, 27 failed/rejected, 26.8 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **2.219** (baseline = 1.000)
- changed vs default: {'threads': 14, 'cpu_mask': '0x5555', 'cpu_strict': True, 'poll': 52, 'prio': '1', 'ubatch': 64, 'n_gpu_layers': 82, 'flash_attn': 'on', 'load_mode': 'dio', 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True, 'vk_disable_mmvq': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 1479.137 | 862.676 | -41.7% (worse) |
| tg_tps (tok/s, higher is better) | 37.305 | 82.793 | +121.9% (better) |
| ttft_s (s, lower is better) | 0.346 | 0.594 | +71.5% (worse) |
| tpot_ms (ms, lower is better) | 26.806 | 12.078 | -54.9% (better) |
| wall_s (s, lower is better) | 21.918 | 12.862 | -41.3% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 2.219 | 82.79 | 862.7 | 0.594 | 12.1 | 13 | {'threads': 14, 'cpu_mask': '0x5555', 'cpu_strict': True, 'poll': 52, 'prio': '1', 'ubatch': 64, 'n_gpu_layers': 82, 'flash_attn': 'on', 'load_mode': 'dio', 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True, 'vk_disable_mmvq': True} |
| 2.218 | 82.74 | 866.8 | 0.591 | 12.1 | 13 | {'threads': 14, 'cpu_mask': '0x5555', 'cpu_strict': True, 'poll': 52, 'prio': '1', 'ubatch': 64, 'n_gpu_layers': 82, 'flash_attn': 'on', 'no_host': True, 'load_mode': 'dio', 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True, 'vk_disable_mmvq': True} |
| 2.217 | 82.72 | 860.0 | 0.595 | 12.1 | 13 | {'threads': 12, 'cpu_mask': '0x5555', 'cpu_strict': True, 'poll': 52, 'ubatch': 64, 'n_gpu_layers': 82, 'load_mode': 'dio', 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True, 'vk_disable_mmvq': True} |
| 2.217 | 82.71 | 863.8 | 0.593 | 12.1 | 13 | {'threads': 14, 'cpu_mask': '0x5555', 'cpu_strict': True, 'poll': 52, 'prio': '1', 'ubatch': 64, 'n_gpu_layers': 82, 'load_mode': 'dio', 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True, 'vk_disable_mmvq': True} |
| 2.217 | 82.70 | 864.6 | 0.592 | 12.1 | 13 | {'threads': 14, 'cpu_mask': '0x5555', 'cpu_strict': True, 'poll': 52, 'prio': '1', 'ubatch': 64, 'n_gpu_layers': 82, 'flash_attn': 'on', 'load_mode': 'dio', 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True, 'vk_disable_mmvq': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.69 0.72 1.58
