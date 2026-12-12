# 20261203-145551_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-10pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Qwen3.5-0.8B-Q8_0.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 21 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, flash_attn, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_disable_host_visible_vidmem, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): {'device': 'Vulkan0', 'n_gpu_layers': 99, 'no_kv_offload': False, 'vk_prefer_host_memory': False}
- space file: <project>/LLMTune/ai_workloads/runs/20261203-145551_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-10pct-claude_throughput/space.json; seeds: defaults + 1
- system knobs tuned: no
- LLM restrict: claude (claude-opus-5-5), LLM call 22.1 s, 18648 tokens in, 2279 out (not in the elapsed time below; see llm_restrict.md)
- budget: test-limit none, stop-after 3600.0s, budget-s 1800s (tuning time)

## Baseline

- source: <project>/LLMTune/ai_workloads/runs/20261203-145551_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-10pct-claude_throughput/warmup/baseline.json (in-run baseline run, mean of 5 trials)
- gen   97.93 tok/s | prompt   6232.1 tok/s | TTFT  0.082 s |   10.2 ms/token | wall    8 s

## Progress

- evaluations executed: 257 ok, 75 failed/rejected, 26.6 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **2.643** (baseline = 1.000)
- changed vs default: {'ubatch': 32, 'cpu_tiled_mm': True, 'load_mode': 'none', 'prio': '2', 'vk_disable_mmvq': True, 'threads': 7, 'flash_attn': 'off', 'no_op_offload': True, 'poll': 11, 'cpu_strict': True, 'vk_disable_f16': True, 'batch': 32, 'cpu_mask': '0x5555'}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 6232.124 | 1799.757 | -71.1% (worse) |
| tg_tps (tok/s, higher is better) | 97.934 | 258.802 | +164.3% (better) |
| ttft_s (s, lower is better) | 0.082 | 0.284 | +246.3% (worse) |
| tpot_ms (ms, lower is better) | 10.211 | 3.864 | -62.2% (better) |
| wall_s (s, lower is better) | 8.305 | 5.087 | -38.8% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 2.643 | 258.80 | 1799.8 | 0.284 | 3.9 | 5 | {'ubatch': 32, 'cpu_tiled_mm': True, 'load_mode': 'none', 'prio': '2', 'vk_disable_mmvq': True, 'threads': 7, 'flash_attn': 'off', 'no_op_offload': True, 'poll': 11, 'cpu_strict': True, 'vk_disable_f16': True, 'batch': 32, 'cpu_mask': '0x5555'} |
| 2.639 | 258.47 | 1808.4 | 0.283 | 3.9 | 5 | {'ubatch': 32, 'cpu_tiled_mm': True, 'load_mode': 'none', 'prio': '2', 'vk_disable_mmvq': True, 'threads': 28, 'flash_attn': 'off', 'no_op_offload': True, 'poll': 11, 'cpu_strict': True, 'vk_disable_f16': True, 'batch': 32, 'cpu_mask': '0x5555'} |
| 2.639 | 258.45 | 1844.1 | 0.278 | 3.9 | 5 | {'ubatch': 32, 'cpu_tiled_mm': True, 'load_mode': 'none', 'prio': '2', 'vk_disable_mmvq': True, 'repack': False, 'cpu_disable_fusion': True, 'threads': 7, 'flash_attn': 'off', 'no_op_offload': True, 'poll': 8, 'cpu_strict': True, 'vk_disable_f16': True, 'batch': 64, 'cpu_mask': '0x5555'} |
| 2.637 | 258.25 | 1803.5 | 0.284 | 3.9 | 5 | {'ubatch': 32, 'cpu_tiled_mm': True, 'load_mode': 'dio', 'prio': '2', 'vk_disable_mmvq': True, 'repack': False, 'threads': 7, 'flash_attn': 'off', 'no_op_offload': True, 'poll': 11, 'vk_disable_f16': True, 'batch': 32, 'cpu_mask': '0x5555'} |
| 2.637 | 258.21 | 1844.8 | 0.278 | 3.9 | 5 | {'ubatch': 32, 'load_mode': 'mmap', 'prio': '1', 'repack': False, 'cpu_disable_fusion': True, 'threads': 7, 'flash_attn': 'off', 'no_op_offload': True, 'poll': 11, 'cpu_strict': True, 'vk_disable_f16': True, 'batch': 64, 'cpu_mask': '0x5555'} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.16 0.08 0.08
