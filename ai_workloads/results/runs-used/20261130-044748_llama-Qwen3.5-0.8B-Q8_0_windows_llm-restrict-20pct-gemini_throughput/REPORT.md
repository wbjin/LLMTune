# 20261130-044748_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20pct-gemini_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Qwen3.5-0.8B-Q8_0.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 21 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, n_gpu_layers, flash_attn, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_disable_host_visible_vidmem, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): {'device': 'Vulkan0', 'no_kv_offload': False, 'vk_prefer_host_memory': False, 'no_op_offload': False}
- space file: <project>/LLMTune/ai_workloads/runs/20261130-044748_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20pct-gemini_throughput/space.json; seeds: defaults + 1
- system knobs tuned: no
- LLM restrict: gemini (gemini-3.6-flash), LLM call 45.3 s, 18836 tokens in, 1752 out (not in the elapsed time below; see llm_restrict.md)
- budget: test-limit none, stop-after 3600.0s, budget-s 1800s (tuning time)

## Baseline

- source: <project>/LLMTune/ai_workloads/runs/20261130-044748_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20pct-gemini_throughput/warmup/baseline.json (in-run baseline run, mean of 5 trials)
- gen   97.78 tok/s | prompt   5950.9 tok/s | TTFT  0.086 s |   10.2 ms/token | wall    8 s

## Progress

- evaluations executed: 245 ok, 63 failed/rejected, 23.3 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **2.144** (baseline = 1.000)
- changed vs default: {'threads': 2, 'prio': '2', 'cpu_strict': True, 'n_gpu_layers': 51, 'batch': 1024, 'cpu_tiled_mm': True, 'poll': 33, 'ubatch': 1024, 'flash_attn': 'off', 'vk_disable_host_visible_vidmem': True, 'no_host': True, 'cpu_disable_fusion': True, 'load_mode': 'mmap+mlock'}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 5950.880 | 6535.705 | +9.8% (better) |
| tg_tps (tok/s, higher is better) | 97.783 | 209.680 | +114.4% (better) |
| ttft_s (s, lower is better) | 0.086 | 0.078 | -8.9% (better) |
| tpot_ms (ms, lower is better) | 10.227 | 4.769 | -53.4% (better) |
| wall_s (s, lower is better) | 8.354 | 4.886 | -41.5% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 2.144 | 209.68 | 6535.7 | 0.078 | 4.8 | 5 | {'threads': 2, 'prio': '2', 'cpu_strict': True, 'n_gpu_layers': 51, 'batch': 1024, 'cpu_tiled_mm': True, 'poll': 33, 'ubatch': 1024, 'flash_attn': 'off', 'vk_disable_host_visible_vidmem': True, 'no_host': True, 'cpu_disable_fusion': True, 'load_mode': 'mmap+mlock'} |
| 2.144 | 209.66 | 6523.6 | 0.078 | 4.8 | 5 | {'threads': 2, 'prio': '2', 'n_gpu_layers': 51, 'batch': 1024, 'cpu_tiled_mm': True, 'poll': 33, 'ubatch': 1024, 'flash_attn': 'off', 'vk_disable_host_visible_vidmem': True, 'no_host': True, 'repack': False, 'cpu_disable_fusion': True, 'load_mode': 'mmap+mlock'} |
| 2.139 | 209.14 | 6520.0 | 0.079 | 4.8 | 5 | {'threads': 2, 'prio': '2', 'cpu_strict': True, 'n_gpu_layers': 51, 'batch': 1024, 'poll': 33, 'ubatch': 1024, 'flash_attn': 'off', 'vk_disable_host_visible_vidmem': True, 'no_host': True, 'cpu_disable_fusion': True, 'load_mode': 'mmap+mlock'} |
| 2.135 | 208.80 | 6517.7 | 0.079 | 4.8 | 5 | {'threads': 2, 'prio': '2', 'cpu_strict': True, 'n_gpu_layers': 60, 'batch': 1024, 'poll': 33, 'ubatch': 1024, 'flash_attn': 'off', 'vk_disable_host_visible_vidmem': True, 'no_host': True, 'cpu_disable_fusion': True, 'load_mode': 'mmap+mlock'} |
| 2.129 | 208.18 | 6509.8 | 0.079 | 4.8 | 5 | {'threads': 2, 'prio': '1', 'cpu_strict': True, 'n_gpu_layers': 51, 'batch': 1024, 'cpu_tiled_mm': True, 'poll': 33, 'ubatch': 1024, 'flash_attn': 'off', 'vk_disable_host_visible_vidmem': True, 'no_host': True, 'cpu_disable_fusion': True, 'load_mode': 'mmap+mlock'} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.11 0.16 0.12
