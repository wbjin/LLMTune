# 20261130-054934_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Qwen3.5-0.8B-Q8_0.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 22 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, n_gpu_layers, flash_attn, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_disable_host_visible_vidmem, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): {'vk_prefer_host_memory': False, 'no_kv_offload': False, 'device': 'Vulkan0'}
- space file: <project>/LLMTune/ai_workloads/runs/20261130-054934_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20pct-claude_throughput/space.json; seeds: defaults + 1
- system knobs tuned: no
- LLM restrict: claude (claude-opus-5-5), LLM call 13.4 s, 24348 tokens in, 1312 out (not in the elapsed time below; see llm_restrict.md)
- budget: test-limit none, stop-after 3600.0s, budget-s 1800s (tuning time)

## Baseline

- source: <project>/LLMTune/ai_workloads/runs/20261130-054934_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20pct-claude_throughput/warmup/baseline.json (in-run baseline run, mean of 5 trials)
- gen   97.49 tok/s | prompt   5947.7 tok/s | TTFT  0.086 s |   10.3 ms/token | wall    8 s

## Progress

- evaluations executed: 202 ok, 48 failed/rejected, 23.7 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **2.187** (baseline = 1.000)
- changed vs default: {'threads': 17, 'cpu_mask': '0x55555555', 'poll': 56, 'prio': '2', 'batch': 256, 'ubatch': 32, 'n_gpu_layers': 51, 'flash_attn': 'off', 'no_op_offload': True, 'repack': False, 'load_mode': 'mlock', 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True, 'vk_disable_mmvq': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 5947.656 | 1799.161 | -69.8% (worse) |
| tg_tps (tok/s, higher is better) | 97.493 | 213.208 | +118.7% (better) |
| ttft_s (s, lower is better) | 0.086 | 0.285 | +230.6% (worse) |
| tpot_ms (ms, lower is better) | 10.257 | 4.690 | -54.3% (better) |
| wall_s (s, lower is better) | 8.415 | 5.736 | -31.8% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 2.187 | 213.21 | 1799.2 | 0.285 | 4.7 | 6 | {'threads': 17, 'cpu_mask': '0x55555555', 'poll': 56, 'prio': '2', 'batch': 256, 'ubatch': 32, 'n_gpu_layers': 51, 'flash_attn': 'off', 'no_op_offload': True, 'repack': False, 'load_mode': 'mlock', 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True, 'vk_disable_mmvq': True} |
| 2.185 | 213.04 | 1799.4 | 0.285 | 4.7 | 6 | {'threads': 17, 'cpu_mask': '0x55555555', 'poll': 56, 'prio': '2', 'batch': 256, 'ubatch': 32, 'n_gpu_layers': 66, 'flash_attn': 'off', 'no_op_offload': True, 'load_mode': 'mlock', 'cpu_tiled_mm': True, 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True, 'vk_disable_mmvq': True} |
| 2.182 | 212.68 | 1778.8 | 0.288 | 4.7 | 6 | {'threads': 17, 'cpu_mask': '0x55555555', 'poll': 99, 'prio': '2', 'batch': 256, 'ubatch': 32, 'n_gpu_layers': 51, 'flash_attn': 'off', 'no_op_offload': True, 'repack': False, 'load_mode': 'mlock', 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_mmvq': True} |
| 2.181 | 212.65 | 1799.6 | 0.285 | 4.7 | 6 | {'threads': 17, 'cpu_mask': '0x55555555', 'poll': 96, 'prio': '2', 'batch': 256, 'ubatch': 32, 'n_gpu_layers': 51, 'flash_attn': 'off', 'no_op_offload': True, 'repack': False, 'load_mode': 'mlock', 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True, 'vk_disable_mmvq': True} |
| 2.179 | 212.41 | 1799.3 | 0.285 | 4.7 | 6 | {'threads': 17, 'cpu_strict': True, 'poll': 56, 'prio': '2', 'batch': 256, 'ubatch': 32, 'n_gpu_layers': 51, 'flash_attn': 'off', 'no_op_offload': True, 'repack': False, 'load_mode': 'mlock', 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True, 'vk_disable_mmvq': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.07 0.17 0.13
