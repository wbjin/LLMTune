# 20261201-095430_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-10+20pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Qwen3.5-0.8B-Q8_0.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 19 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, flash_attn, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): {'vk_disable_host_visible_vidmem': True, 'vk_prefer_host_memory': False, 'no_kv_offload': False, 'n_gpu_layers': 99, 'device': 'Vulkan0', 'vk_disable_f16': False}
- space file: <project>/LLMTune/ai_workloads/runs/20261201-095430_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-10+20pct-claude_throughput/space_2.json; seeds: defaults + 1
- system knobs tuned: no
- LLM restrict: claude (claude-opus-5-5), LLM call 18.8 s, 34118 tokens in, 1846 out (not in the elapsed time below; see llm_restrict.md)
- budget: test-limit none, stop-after 3600.0s, budget-s 1800s (tuning time)

## Baseline

- source: <project>/LLMTune/ai_workloads/runs/20261201-095430_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-10+20pct-claude_throughput/warmup/baseline.json (in-run baseline run, mean of 5 trials)
- gen   96.39 tok/s | prompt   6221.9 tok/s | TTFT  0.082 s |   10.4 ms/token | wall    9 s

## Progress

- evaluations executed: 247 ok, 55 failed/rejected, 23.7 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **2.176** (baseline = 1.000)
- changed vs default: {'vk_disable_host_visible_vidmem': True, 'threads': 12, 'cpu_mask': '0x55555555', 'poll': 92, 'prio': '2', 'batch': 1024, 'ubatch': 32, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'repack': False, 'load_mode': 'none', 'cpu_tiled_mm': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 6221.913 | 1763.111 | -71.7% (worse) |
| tg_tps (tok/s, higher is better) | 96.387 | 209.735 | +117.6% (better) |
| ttft_s (s, lower is better) | 0.082 | 0.290 | +252.9% (worse) |
| tpot_ms (ms, lower is better) | 10.375 | 4.768 | -54.0% (better) |
| wall_s (s, lower is better) | 8.553 | 5.812 | -32.1% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 2.176 | 209.74 | 1763.1 | 0.290 | 4.8 | 6 | {'vk_disable_host_visible_vidmem': True, 'threads': 12, 'cpu_mask': '0x55555555', 'poll': 92, 'prio': '2', 'batch': 1024, 'ubatch': 32, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'repack': False, 'load_mode': 'none', 'cpu_tiled_mm': True} |
| 2.172 | 209.34 | 1762.1 | 0.291 | 4.8 | 6 | {'vk_disable_host_visible_vidmem': True, 'threads': 12, 'cpu_mask': '0x55555555', 'poll': 92, 'prio': '2', 'batch': 1024, 'ubatch': 32, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'load_mode': 'none', 'cpu_tiled_mm': True, 'vk_disable_mmvq': True} |
| 2.170 | 209.15 | 1763.8 | 0.290 | 4.8 | 6 | {'vk_disable_host_visible_vidmem': True, 'threads': 30, 'cpu_mask': '0x55555555', 'poll': 97, 'prio': '2', 'batch': 1024, 'ubatch': 32, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'load_mode': 'none'} |
| 2.168 | 208.96 | 1767.5 | 0.290 | 4.8 | 6 | {'vk_disable_host_visible_vidmem': True, 'threads': 12, 'cpu_mask': '0x55555555', 'poll': 97, 'prio': '2', 'batch': 1024, 'ubatch': 32, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'load_mode': 'none', 'vk_disable_mmvq': True} |
| 2.168 | 208.94 | 1767.2 | 0.290 | 4.8 | 6 | {'vk_disable_host_visible_vidmem': True, 'threads': 12, 'cpu_mask': '0x5555', 'poll': 97, 'prio': '2', 'batch': 1024, 'ubatch': 32, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'load_mode': 'none', 'vk_disable_mmvq': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.19 0.16 0.12
