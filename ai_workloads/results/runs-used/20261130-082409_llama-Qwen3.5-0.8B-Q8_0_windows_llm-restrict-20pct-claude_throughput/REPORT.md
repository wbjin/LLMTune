# 20261130-082409_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Qwen3.5-0.8B-Q8_0.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 22 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, n_gpu_layers, flash_attn, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_disable_host_visible_vidmem, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): {'device': 'Vulkan0', 'no_kv_offload': False, 'vk_prefer_host_memory': False}
- space file: <project>/LLMTune/ai_workloads/runs/20261130-082409_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20pct-claude_throughput/space.json; seeds: defaults + 1
- system knobs tuned: no
- LLM restrict: claude (claude-opus-5-5), LLM call 18.0 s, 24690 tokens in, 1770 out (not in the elapsed time below; see llm_restrict.md)
- budget: test-limit none, stop-after 3600.0s, budget-s 1800s (tuning time)

## Baseline

- source: <project>/LLMTune/ai_workloads/runs/20261130-082409_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20pct-claude_throughput/warmup/baseline.json (in-run baseline run, mean of 5 trials)
- gen   97.79 tok/s | prompt   5962.7 tok/s | TTFT  0.086 s |   10.2 ms/token | wall    8 s

## Progress

- evaluations executed: 153 ok, 25 failed/rejected, 23.7 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **2.184** (baseline = 1.000)
- changed vs default: {'cpu_mask': '0xFFFFFFFF', 'poll': 87, 'ubatch': 32, 'n_gpu_layers': 30, 'flash_attn': 'off', 'load_mode': 'dio', 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 5962.699 | 1799.096 | -69.8% (worse) |
| tg_tps (tok/s, higher is better) | 97.785 | 213.576 | +118.4% (better) |
| ttft_s (s, lower is better) | 0.086 | 0.285 | +231.4% (worse) |
| tpot_ms (ms, lower is better) | 10.227 | 4.682 | -54.2% (better) |
| wall_s (s, lower is better) | 8.357 | 5.742 | -31.3% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 2.184 | 213.58 | 1799.1 | 0.285 | 4.7 | 6 | {'cpu_mask': '0xFFFFFFFF', 'poll': 87, 'ubatch': 32, 'n_gpu_layers': 30, 'flash_attn': 'off', 'load_mode': 'dio', 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True} |
| 2.179 | 213.08 | 1728.6 | 0.296 | 4.7 | 6 | {'cpu_mask': '0xFFFFFFFF', 'poll': 87, 'batch': 32, 'ubatch': 32, 'n_gpu_layers': 30, 'flash_attn': 'off', 'load_mode': 'dio', 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True} |
| 2.175 | 212.65 | 1796.8 | 0.285 | 4.7 | 6 | {'cpu_mask': '0xFFFFFFFF', 'cpu_strict': True, 'poll': 87, 'ubatch': 32, 'n_gpu_layers': 30, 'flash_attn': 'off', 'load_mode': 'dio', 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True} |
| 2.173 | 212.48 | 1800.0 | 0.284 | 4.7 | 6 | {'cpu_strict': True, 'poll': 87, 'ubatch': 32, 'n_gpu_layers': 30, 'flash_attn': 'off', 'load_mode': 'dio', 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True} |
| 2.172 | 212.35 | 1799.5 | 0.285 | 4.7 | 6 | {'threads': 15, 'cpu_mask': '0xFFFFFFFF', 'cpu_strict': True, 'poll': 99, 'ubatch': 32, 'n_gpu_layers': 30, 'flash_attn': 'off', 'no_op_offload': True, 'load_mode': 'dio', 'cpu_tiled_mm': True, 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True, 'vk_disable_mmvq': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.10 0.17 0.12
