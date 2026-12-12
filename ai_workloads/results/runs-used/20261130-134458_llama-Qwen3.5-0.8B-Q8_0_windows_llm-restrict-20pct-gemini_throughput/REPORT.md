# 20261130-134458_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20pct-gemini_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Qwen3.5-0.8B-Q8_0.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 21 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, n_gpu_layers, flash_attn, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_disable_host_visible_vidmem, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): {'device': 'Vulkan0', 'vk_prefer_host_memory': False, 'vk_disable_f16': False, 'no_kv_offload': False}
- space file: <project>/LLMTune/ai_workloads/runs/20261130-134458_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20pct-gemini_throughput/space.json; seeds: defaults + 1
- system knobs tuned: no
- LLM restrict: gemini (gemini-3.6-flash), LLM call 39.9 s, 12720 tokens in, 2231 out (not in the elapsed time below; see llm_restrict.md)
- budget: test-limit none, stop-after 3600.0s, budget-s 1800s (tuning time)

## Baseline

- source: <project>/LLMTune/ai_workloads/runs/20261130-134458_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20pct-gemini_throughput/warmup/baseline.json (in-run baseline run, mean of 5 trials)
- gen   94.66 tok/s | prompt   5817.6 tok/s | TTFT  0.088 s |   10.6 ms/token | wall    9 s

## Progress

- evaluations executed: 159 ok, 29 failed/rejected, 23.5 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **2.189** (baseline = 1.000)
- changed vs default: {'threads': 24, 'cpu_mask': '0xFFFF', 'cpu_strict': True, 'poll': 92, 'ubatch': 32, 'n_gpu_layers': 82, 'flash_attn': 'off', 'no_host': True, 'repack': False, 'vk_disable_host_visible_vidmem': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 5817.644 | 1742.952 | -70.0% (worse) |
| tg_tps (tok/s, higher is better) | 94.660 | 207.178 | +118.9% (better) |
| ttft_s (s, lower is better) | 0.088 | 0.294 | +233.8% (worse) |
| tpot_ms (ms, lower is better) | 10.564 | 4.827 | -54.3% (better) |
| wall_s (s, lower is better) | 8.641 | 6.120 | -29.2% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 2.189 | 207.18 | 1743.0 | 0.294 | 4.8 | 6 | {'threads': 24, 'cpu_mask': '0xFFFF', 'cpu_strict': True, 'poll': 92, 'ubatch': 32, 'n_gpu_layers': 82, 'flash_attn': 'off', 'no_host': True, 'repack': False, 'vk_disable_host_visible_vidmem': True} |
| 2.183 | 206.69 | 1738.9 | 0.294 | 4.8 | 6 | {'threads': 24, 'cpu_mask': '0xFFFF', 'cpu_strict': True, 'poll': 92, 'ubatch': 32, 'n_gpu_layers': 82, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'vk_disable_host_visible_vidmem': True} |
| 2.183 | 206.64 | 1725.7 | 0.297 | 4.8 | 6 | {'threads': 24, 'cpu_mask': '0xFFFF', 'cpu_strict': True, 'poll': 0, 'ubatch': 32, 'n_gpu_layers': 47, 'flash_attn': 'off', 'no_host': True, 'repack': False, 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True} |
| 2.183 | 206.64 | 1737.6 | 0.295 | 4.8 | 6 | {'threads': 31, 'cpu_mask': '0xFFFF', 'cpu_strict': True, 'poll': 92, 'ubatch': 32, 'n_gpu_layers': 82, 'flash_attn': 'off', 'no_host': True, 'repack': False, 'load_mode': 'none', 'vk_disable_host_visible_vidmem': True} |
| 2.182 | 206.54 | 1738.6 | 0.294 | 4.8 | 6 | {'threads': 24, 'cpu_mask': '0xFFFF', 'poll': 92, 'ubatch': 32, 'n_gpu_layers': 82, 'flash_attn': 'off', 'no_host': True, 'repack': False, 'load_mode': 'mmap+mlock', 'vk_disable_host_visible_vidmem': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.05 0.11 0.13
