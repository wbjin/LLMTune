# 20261203-192407_llama-Qwen3.5-4B-Q4_K_M_windows_llm-restrict-35pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Qwen3.5-4B-Q4_K_M.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 20 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, flash_attn, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_disable_host_visible_vidmem, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): {'vk_prefer_host_memory': False, 'n_gpu_layers': 99, 'no_kv_offload': False, 'device': 'Vulkan0', 'vk_disable_f16': False}
- space file: <project>/LLMTune/ai_workloads/runs/20261203-192407_llama-Qwen3.5-4B-Q4_K_M_windows_llm-restrict-35pct-claude_throughput/space.json; seeds: defaults + 1
- system knobs tuned: no
- LLM restrict: claude (claude-opus-5-5), LLM call 20.6 s, 19960 tokens in, 2034 out (not in the elapsed time below; see llm_restrict.md)
- budget: test-limit none, stop-after 3600.0s, budget-s 1800s (tuning time)

## Baseline

- source: <project>/LLMTune/ai_workloads/runs/20261203-192407_llama-Qwen3.5-4B-Q4_K_M_windows_llm-restrict-35pct-claude_throughput/warmup/baseline.json (in-run baseline run, mean of 5 trials)
- gen   37.52 tok/s | prompt   1479.3 tok/s | TTFT  0.346 s |   26.7 ms/token | wall   22 s

## Progress

- evaluations executed: 77 ok, 9 failed/rejected, 19.2 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **2.189** (baseline = 1.000)
- changed vs default: {'threads': 32, 'cpu_mask': '0x5555', 'poll': 33, 'prio': '1', 'batch': 4096, 'ubatch': 64, 'flash_attn': 'off', 'no_op_offload': True, 'repack': False, 'load_mode': 'mlock', 'vk_disable_host_visible_vidmem': True, 'vk_force_mmvq': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 1479.258 | 843.630 | -43.0% (worse) |
| tg_tps (tok/s, higher is better) | 37.517 | 82.141 | +118.9% (better) |
| ttft_s (s, lower is better) | 0.346 | 0.607 | +75.3% (worse) |
| tpot_ms (ms, lower is better) | 26.654 | 12.174 | -54.3% (better) |
| wall_s (s, lower is better) | 21.827 | 13.043 | -40.2% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 2.189 | 82.14 | 843.6 | 0.607 | 12.2 | 13 | {'threads': 32, 'cpu_mask': '0x5555', 'poll': 33, 'prio': '1', 'batch': 4096, 'ubatch': 64, 'flash_attn': 'off', 'no_op_offload': True, 'repack': False, 'load_mode': 'mlock', 'vk_disable_host_visible_vidmem': True, 'vk_force_mmvq': True} |
| 2.189 | 82.13 | 843.9 | 0.607 | 12.2 | 13 | {'threads': 32, 'cpu_mask': '0x5555', 'poll': 33, 'batch': 4096, 'ubatch': 64, 'flash_attn': 'off', 'no_op_offload': True, 'repack': False, 'load_mode': 'mlock', 'vk_disable_host_visible_vidmem': True, 'vk_force_mmvq': True} |
| 2.189 | 82.13 | 1399.2 | 0.366 | 12.2 | 12 | {'threads': 32, 'cpu_mask': '0x5555', 'poll': 33, 'batch': 4096, 'ubatch': 256, 'flash_attn': 'off', 'no_op_offload': True, 'repack': False, 'load_mode': 'mlock', 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True} |
| 2.188 | 82.10 | 854.1 | 0.599 | 12.2 | 13 | {'threads': 32, 'cpu_mask': '0x5555', 'poll': 33, 'prio': '1', 'batch': 4096, 'ubatch': 64, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'repack': False, 'load_mode': 'mlock', 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True, 'vk_force_mmvq': True} |
| 2.188 | 82.09 | 1398.6 | 0.366 | 12.2 | 12 | {'threads': 19, 'cpu_mask': '0x5555', 'poll': 33, 'batch': 4096, 'ubatch': 256, 'flash_attn': 'off', 'no_op_offload': True, 'repack': False, 'load_mode': 'mlock', 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.16 0.26 0.20
