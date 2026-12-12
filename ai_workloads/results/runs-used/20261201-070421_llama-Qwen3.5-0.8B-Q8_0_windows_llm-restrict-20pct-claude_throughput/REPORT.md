# 20261201-070421_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Qwen3.5-0.8B-Q8_0.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 21 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, flash_attn, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_disable_host_visible_vidmem, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): {'vk_prefer_host_memory': False, 'no_kv_offload': False, 'n_gpu_layers': 99, 'device': 'Vulkan0'}
- space file: <project>/LLMTune/ai_workloads/runs/20261201-070421_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20pct-claude_throughput/space.json; seeds: defaults + 1
- system knobs tuned: no
- LLM restrict: claude (claude-opus-5-5), LLM call 15.4 s, 18866 tokens in, 1471 out (not in the elapsed time below; see llm_restrict.md)
- budget: test-limit none, stop-after 3600.0s, budget-s 1800s (tuning time)

## Baseline

- source: <project>/LLMTune/ai_workloads/runs/20261201-070421_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20pct-claude_throughput/warmup/baseline.json (in-run baseline run, mean of 5 trials)
- gen   97.92 tok/s | prompt   6282.5 tok/s | TTFT  0.081 s |   10.2 ms/token | wall    8 s

## Progress

- evaluations executed: 240 ok, 25 failed/rejected, 23.7 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **2.141** (baseline = 1.000)
- changed vs default: {'threads': 4, 'cpu_mask': '0xFFFFFFFF', 'poll': 12, 'batch': 4096, 'ubatch': 128, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'cpu_tiled_mm': True, 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True, 'vk_disable_mmvq': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 6282.526 | 4294.038 | -31.7% (worse) |
| tg_tps (tok/s, higher is better) | 97.919 | 209.625 | +114.1% (better) |
| ttft_s (s, lower is better) | 0.081 | 0.119 | +46.3% (worse) |
| tpot_ms (ms, lower is better) | 10.213 | 4.770 | -53.3% (better) |
| wall_s (s, lower is better) | 8.351 | 5.012 | -40.0% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 2.141 | 209.63 | 4294.0 | 0.119 | 4.8 | 5 | {'threads': 4, 'cpu_mask': '0xFFFFFFFF', 'poll': 12, 'batch': 4096, 'ubatch': 128, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'cpu_tiled_mm': True, 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True, 'vk_disable_mmvq': True} |
| 2.140 | 209.56 | 4258.9 | 0.120 | 4.8 | 5 | {'threads': 4, 'cpu_mask': '0xFFFFFFFF', 'poll': 12, 'batch': 4096, 'ubatch': 128, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'cpu_tiled_mm': True, 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_mmvq': True} |
| 2.140 | 209.53 | 4309.0 | 0.119 | 4.8 | 5 | {'threads': 13, 'cpu_mask': '0xFFFFFFFF', 'poll': 43, 'prio': '1', 'batch': 4096, 'ubatch': 128, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True, 'vk_disable_mmvq': True} |
| 2.139 | 209.48 | 4244.3 | 0.121 | 4.8 | 5 | {'threads': 4, 'cpu_mask': '0xFFFFFFFF', 'poll': 96, 'batch': 4096, 'ubatch': 128, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'cpu_tiled_mm': True, 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_mmvq': True} |
| 2.139 | 209.47 | 4308.7 | 0.119 | 4.8 | 5 | {'threads': 4, 'cpu_mask': '0x55555555', 'poll': 12, 'batch': 4096, 'ubatch': 128, 'flash_attn': 'off', 'cpu_tiled_mm': True, 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.06 0.10 0.09
