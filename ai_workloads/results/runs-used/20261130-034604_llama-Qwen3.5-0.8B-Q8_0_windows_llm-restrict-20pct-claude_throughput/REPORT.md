# 20261130-034604_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Qwen3.5-0.8B-Q8_0.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 22 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, n_gpu_layers, device, flash_attn, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_disable_host_visible_vidmem, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_force_mmvq
- pinned (every evaluation): {'no_kv_offload': False, 'vk_prefer_host_memory': False, 'vk_disable_mmvq': False}
- space file: <project>/LLMTune/ai_workloads/runs/20261130-034604_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20pct-claude_throughput/space.json; seeds: defaults + 1
- system knobs tuned: no
- LLM restrict: claude (claude-opus-5-5), LLM call 22.2 s, 24509 tokens in, 2236 out (not in the elapsed time below; see llm_restrict.md)
- budget: test-limit none, stop-after 3600.0s, budget-s 1800s (tuning time)

## Baseline

- source: <project>/LLMTune/ai_workloads/runs/20261130-034604_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20pct-claude_throughput/warmup/baseline.json (in-run baseline run, mean of 5 trials)
- gen   96.13 tok/s | prompt   5884.6 tok/s | TTFT  0.087 s |   10.4 ms/token | wall    8 s

## Progress

- evaluations executed: 223 ok, 8 failed/rejected, 22.9 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **2.212** (baseline = 1.000)
- changed vs default: {'threads': 28, 'cpu_mask': '0xFFFF', 'cpu_strict': True, 'poll': 48, 'prio': '1', 'batch': 1024, 'ubatch': 32, 'n_gpu_layers': 73, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'load_mode': 'mmap', 'cpu_tiled_mm': True, 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 5884.574 | 1782.727 | -69.7% (worse) |
| tg_tps (tok/s, higher is better) | 96.128 | 212.600 | +121.2% (better) |
| ttft_s (s, lower is better) | 0.087 | 0.287 | +230.1% (worse) |
| tpot_ms (ms, lower is better) | 10.403 | 4.704 | -54.8% (better) |
| wall_s (s, lower is better) | 8.488 | 5.980 | -29.5% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 2.212 | 212.60 | 1782.7 | 0.287 | 4.7 | 6 | {'threads': 28, 'cpu_mask': '0xFFFF', 'cpu_strict': True, 'poll': 48, 'prio': '1', 'batch': 1024, 'ubatch': 32, 'n_gpu_layers': 73, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'load_mode': 'mmap', 'cpu_tiled_mm': True, 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True} |
| 2.211 | 212.54 | 1772.8 | 0.289 | 4.7 | 6 | {'threads': 28, 'cpu_mask': '0xFFFF', 'cpu_strict': True, 'poll': 48, 'batch': 1024, 'ubatch': 32, 'n_gpu_layers': 65, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'load_mode': 'mmap', 'cpu_tiled_mm': True, 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True} |
| 2.209 | 212.31 | 1773.8 | 0.289 | 4.7 | 6 | {'threads': 12, 'cpu_mask': '0xFFFF', 'cpu_strict': True, 'poll': 12, 'batch': 1024, 'ubatch': 32, 'n_gpu_layers': 65, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'cpu_tiled_mm': True, 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True} |
| 2.207 | 212.17 | 1782.0 | 0.287 | 4.7 | 6 | {'threads': 28, 'cpu_mask': '0xFFFF', 'cpu_strict': True, 'poll': 48, 'prio': '1', 'batch': 1024, 'ubatch': 32, 'n_gpu_layers': 73, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'load_mode': 'mmap', 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True} |
| 2.204 | 211.90 | 1778.4 | 0.288 | 4.7 | 6 | {'threads': 28, 'cpu_mask': '0xFFFF', 'cpu_strict': True, 'poll': 12, 'batch': 1024, 'ubatch': 32, 'n_gpu_layers': 65, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'load_mode': 'mmap', 'cpu_tiled_mm': True, 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.15 0.19 0.18
