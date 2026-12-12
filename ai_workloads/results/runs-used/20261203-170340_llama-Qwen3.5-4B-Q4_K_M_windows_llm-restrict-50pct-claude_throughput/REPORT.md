# 20261203-170340_llama-Qwen3.5-4B-Q4_K_M_windows_llm-restrict-50pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Qwen3.5-4B-Q4_K_M.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 21 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, n_gpu_layers, flash_attn, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): {'vk_disable_host_visible_vidmem': True, 'vk_prefer_host_memory': False, 'no_kv_offload': False, 'device': 'Vulkan0'}
- space file: <project>/LLMTune/ai_workloads/runs/20261203-170340_llama-Qwen3.5-4B-Q4_K_M_windows_llm-restrict-50pct-claude_throughput/space.json; seeds: defaults + 1
- system knobs tuned: no
- LLM restrict: claude (claude-opus-5-5), LLM call 16.4 s, 29553 tokens in, 1699 out (not in the elapsed time below; see llm_restrict.md)
- budget: test-limit none, stop-after 3600.0s, budget-s 1800s (tuning time)

## Baseline

- source: <project>/LLMTune/ai_workloads/runs/20261203-170340_llama-Qwen3.5-4B-Q4_K_M_windows_llm-restrict-50pct-claude_throughput/warmup/baseline.json (in-run baseline run, mean of 5 trials)
- gen   36.46 tok/s | prompt   1453.8 tok/s | TTFT  0.352 s |   27.4 ms/token | wall   23 s

## Progress

- evaluations executed: 59 ok, 8 failed/rejected, 13.8 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **2.226** (baseline = 1.000)
- changed vs default: {'vk_disable_host_visible_vidmem': True, 'threads': 28, 'cpu_mask': '0x55555555', 'batch': 128, 'ubatch': 64, 'n_gpu_layers': 72, 'no_op_offload': True, 'no_host': True, 'vk_disable_mmvq': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 1453.789 | 823.265 | -43.4% (worse) |
| tg_tps (tok/s, higher is better) | 36.458 | 81.156 | +122.6% (better) |
| ttft_s (s, lower is better) | 0.352 | 0.622 | +76.6% (worse) |
| tpot_ms (ms, lower is better) | 27.429 | 12.322 | -55.1% (better) |
| wall_s (s, lower is better) | 22.530 | 14.368 | -36.2% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 2.226 | 81.16 | 823.3 | 0.622 | 12.3 | 14 | {'vk_disable_host_visible_vidmem': True, 'threads': 28, 'cpu_mask': '0x55555555', 'batch': 128, 'ubatch': 64, 'n_gpu_layers': 72, 'no_op_offload': True, 'no_host': True, 'vk_disable_mmvq': True} |
| 2.225 | 81.13 | 829.7 | 0.617 | 12.3 | 14 | {'vk_disable_host_visible_vidmem': True, 'threads': 28, 'cpu_mask': '0x55555555', 'ubatch': 64, 'n_gpu_layers': 96, 'no_op_offload': True, 'vk_disable_mmvq': True} |
| 2.224 | 81.09 | 831.0 | 0.616 | 12.3 | 14 | {'vk_disable_host_visible_vidmem': True, 'threads': 28, 'cpu_mask': '0x55555555', 'poll': 49, 'ubatch': 64, 'n_gpu_layers': 67, 'no_op_offload': True, 'vk_disable_mmvq': True} |
| 2.224 | 81.08 | 830.9 | 0.616 | 12.3 | 14 | {'vk_disable_host_visible_vidmem': True, 'threads': 21, 'cpu_mask': '0xFFFFFFFF', 'prio': '2', 'ubatch': 64, 'n_gpu_layers': 96, 'no_op_offload': True, 'vk_disable_mmvq': True} |
| 2.224 | 81.07 | 830.7 | 0.616 | 12.3 | 14 | {'vk_disable_host_visible_vidmem': True, 'threads': 28, 'batch': 256, 'ubatch': 64, 'n_gpu_layers': 41, 'no_op_offload': True, 'vk_disable_mmvq': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.32 0.24 0.15
