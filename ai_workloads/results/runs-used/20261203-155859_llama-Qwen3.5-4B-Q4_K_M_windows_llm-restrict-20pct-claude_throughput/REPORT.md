# 20261203-155859_llama-Qwen3.5-4B-Q4_K_M_windows_llm-restrict-20pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Qwen3.5-4B-Q4_K_M.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 20 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, flash_attn, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_disable_host_visible_vidmem, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq
- pinned (every evaluation): {'n_gpu_layers': 99, 'no_kv_offload': False, 'vk_prefer_host_memory': False, 'device': 'Vulkan0', 'vk_force_mmvq': False}
- space file: <project>/LLMTune/ai_workloads/runs/20261203-155859_llama-Qwen3.5-4B-Q4_K_M_windows_llm-restrict-20pct-claude_throughput/space.json; seeds: defaults + 1
- system knobs tuned: no
- LLM restrict: claude (claude-opus-5-5), LLM call 21.0 s, 17885 tokens in, 2139 out (not in the elapsed time below; see llm_restrict.md)
- budget: test-limit none, stop-after 3600.0s, budget-s 1800s (tuning time)

## Baseline

- source: <project>/LLMTune/ai_workloads/runs/20261203-155859_llama-Qwen3.5-4B-Q4_K_M_windows_llm-restrict-20pct-claude_throughput/warmup/baseline.json (in-run baseline run, mean of 5 trials)
- gen   37.57 tok/s | prompt   1481.5 tok/s | TTFT  0.346 s |   26.6 ms/token | wall   22 s

## Progress

- evaluations executed: 91 ok, 16 failed/rejected, 23.8 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **2.203** (baseline = 1.000)
- changed vs default: {'threads': 22, 'cpu_strict': True, 'poll': 77, 'batch': 4096, 'ubatch': 1024, 'flash_attn': 'off', 'no_op_offload': True, 'load_mode': 'none', 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_mmvq': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 1481.476 | 1510.985 | +2.0% (better) |
| tg_tps (tok/s, higher is better) | 37.572 | 82.772 | +120.3% (better) |
| ttft_s (s, lower is better) | 0.346 | 0.339 | -2.0% (better) |
| tpot_ms (ms, lower is better) | 26.616 | 12.081 | -54.6% (better) |
| wall_s (s, lower is better) | 21.812 | 11.319 | -48.1% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 2.203 | 82.77 | 1511.0 | 0.339 | 12.1 | 11 | {'threads': 22, 'cpu_strict': True, 'poll': 77, 'batch': 4096, 'ubatch': 1024, 'flash_attn': 'off', 'no_op_offload': True, 'load_mode': 'none', 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_mmvq': True} |
| 2.201 | 82.71 | 1511.5 | 0.339 | 12.1 | 11 | {'threads': 22, 'poll': 77, 'prio': '1', 'batch': 4096, 'ubatch': 1024, 'flash_attn': 'off', 'no_op_offload': True, 'load_mode': 'none', 'cpu_tiled_mm': True, 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_mmvq': True} |
| 2.201 | 82.68 | 1513.3 | 0.338 | 12.1 | 11 | {'threads': 22, 'cpu_strict': True, 'poll': 77, 'prio': '2', 'ubatch': 1024, 'flash_attn': 'off', 'no_op_offload': True, 'load_mode': 'none', 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_mmvq': True} |
| 2.201 | 82.68 | 1512.0 | 0.339 | 12.1 | 12 | {'threads': 22, 'poll': 77, 'prio': '1', 'batch': 4096, 'ubatch': 1024, 'flash_attn': 'off', 'load_mode': 'mmap+mlock', 'cpu_tiled_mm': True, 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_mmvq': True} |
| 2.200 | 82.67 | 1513.0 | 0.338 | 12.1 | 11 | {'threads': 22, 'cpu_strict': True, 'poll': 77, 'prio': '1', 'batch': 4096, 'ubatch': 1024, 'flash_attn': 'off', 'no_op_offload': True, 'load_mode': 'none', 'cpu_tiled_mm': True, 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_mmvq': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.26 0.22 0.18
