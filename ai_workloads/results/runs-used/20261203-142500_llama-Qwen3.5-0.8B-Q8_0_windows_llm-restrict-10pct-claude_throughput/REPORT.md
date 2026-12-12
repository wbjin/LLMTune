# 20261203-142500_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-10pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Qwen3.5-0.8B-Q8_0.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 21 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, flash_attn, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_disable_host_visible_vidmem, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): {'n_gpu_layers': 99, 'no_kv_offload': False, 'vk_prefer_host_memory': False, 'device': 'Vulkan0'}
- space file: <project>/LLMTune/ai_workloads/runs/20261203-142500_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-10pct-claude_throughput/space.json; seeds: defaults + 1
- system knobs tuned: no
- LLM restrict: claude (claude-opus-5-5), LLM call 12.4 s, 14252 tokens in, 1166 out (not in the elapsed time below; see llm_restrict.md)
- budget: test-limit none, stop-after 3600.0s, budget-s 1800s (tuning time)

## Baseline

- source: <project>/LLMTune/ai_workloads/runs/20261203-142500_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-10pct-claude_throughput/warmup/baseline.json (in-run baseline run, mean of 5 trials)
- gen   97.22 tok/s | prompt   6218.0 tok/s | TTFT  0.082 s |   10.3 ms/token | wall    8 s

## Progress

- evaluations executed: 270 ok, 51 failed/rejected, 26.7 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **2.663** (baseline = 1.000)
- changed vs default: {'threads': 10, 'cpu_mask': '0xFFFF', 'cpu_strict': True, 'poll': 36, 'prio': '2', 'batch': 4096, 'ubatch': 32, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'load_mode': 'mlock', 'cpu_tiled_mm': True, 'cpu_disable_fusion': True, 'vk_disable_f16': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 6217.972 | 1873.517 | -69.9% (worse) |
| tg_tps (tok/s, higher is better) | 97.221 | 258.922 | +166.3% (better) |
| ttft_s (s, lower is better) | 0.082 | 0.273 | +231.9% (worse) |
| tpot_ms (ms, lower is better) | 10.286 | 3.862 | -62.5% (better) |
| wall_s (s, lower is better) | 8.388 | 5.122 | -38.9% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 2.663 | 258.92 | 1873.5 | 0.273 | 3.9 | 5 | {'threads': 10, 'cpu_mask': '0xFFFF', 'cpu_strict': True, 'poll': 36, 'prio': '2', 'batch': 4096, 'ubatch': 32, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'load_mode': 'mlock', 'cpu_tiled_mm': True, 'cpu_disable_fusion': True, 'vk_disable_f16': True} |
| 2.663 | 258.86 | 1879.6 | 0.272 | 3.9 | 5 | {'threads': 10, 'cpu_mask': '0xFFFF', 'cpu_strict': True, 'poll': 36, 'prio': '2', 'batch': 4096, 'ubatch': 32, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'repack': False, 'load_mode': 'mlock', 'cpu_tiled_mm': True, 'cpu_disable_fusion': True, 'vk_disable_f16': True} |
| 2.662 | 258.78 | 1876.2 | 0.273 | 3.9 | 5 | {'threads': 10, 'cpu_mask': '0xFFFF', 'cpu_strict': True, 'poll': 36, 'prio': '2', 'batch': 4096, 'ubatch': 32, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'repack': False, 'load_mode': 'dio', 'cpu_tiled_mm': True, 'cpu_disable_fusion': True, 'vk_disable_f16': True, 'vk_disable_mmvq': True} |
| 2.661 | 258.74 | 1874.5 | 0.273 | 3.9 | 5 | {'threads': 10, 'cpu_mask': '0xFFFF', 'cpu_strict': True, 'poll': 5, 'prio': '2', 'batch': 4096, 'ubatch': 32, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'repack': False, 'load_mode': 'dio', 'cpu_tiled_mm': True, 'vk_disable_f16': True, 'vk_disable_mmvq': True} |
| 2.661 | 258.74 | 1877.6 | 0.273 | 3.9 | 5 | {'threads': 10, 'cpu_mask': '0xFFFF', 'cpu_strict': True, 'poll': 36, 'prio': '1', 'batch': 4096, 'ubatch': 32, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'repack': False, 'load_mode': 'mlock', 'cpu_tiled_mm': True, 'cpu_disable_fusion': True, 'vk_disable_f16': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.13 0.15 0.08
