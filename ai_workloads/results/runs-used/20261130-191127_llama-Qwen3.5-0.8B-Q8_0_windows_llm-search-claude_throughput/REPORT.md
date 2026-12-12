# 20261130-191127_llama-Qwen3.5-0.8B-Q8_0_windows_llm-search-claude_throughput

**LLM SEARCH: OpenTuner's default bandit ensemble plus an LLM technique (claude, claude-opus-5-5) that proposes one configuration per turn. Prompt: <project>/LLMTune/ai_workloads/prompts/search.txt**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Qwen3.5-0.8B-Q8_0.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 25 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, n_gpu_layers, device, flash_attn, no_kv_offload, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_prefer_host_memory, vk_disable_host_visible_vidmem, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): none
- space file: none (default registry); seeds: defaults + 0
- system knobs tuned: no
- budget: test-limit none, stop-after 3600.0s, budget-s 1800s (tuning time)

## Baseline

- source: measured at the start of this run: mean of 5/5 default-config trials, 44.9 s, not in the tuning time (baseline.json)
- gen   96.95 tok/s | prompt   5908.6 tok/s | TTFT  0.087 s |   10.3 ms/token | wall    8 s

## Progress

- evaluations executed: 100 ok, 15 failed/rejected, 30.0 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **2.187** (baseline = 1.000)
- changed vs default: {'threads': 12, 'batch': 1024, 'ubatch': 32, 'n_gpu_layers': 94, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 5908.568 | 1773.075 | -70.0% (worse) |
| tg_tps (tok/s, higher is better) | 96.946 | 212.015 | +118.7% (better) |
| ttft_s (s, lower is better) | 0.087 | 0.289 | +233.2% (worse) |
| tpot_ms (ms, lower is better) | 10.315 | 4.717 | -54.3% (better) |
| wall_s (s, lower is better) | 8.402 | 6.040 | -28.1% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 2.187 | 212.01 | 1773.1 | 0.289 | 4.7 | 6 | {'threads': 12, 'batch': 1024, 'ubatch': 32, 'n_gpu_layers': 94, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True} |
| 2.184 | 211.76 | 1796.8 | 0.285 | 4.7 | 6 | {'threads': 12, 'poll': 100, 'prio': '2', 'batch': 1024, 'ubatch': 32, 'n_gpu_layers': 94, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True} |
| 2.181 | 211.47 | 1772.0 | 0.289 | 4.7 | 6 | {'threads': 12, 'batch': 256, 'ubatch': 32, 'n_gpu_layers': 94, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True} |
| 2.180 | 211.39 | 1771.7 | 0.289 | 4.7 | 6 | {'threads': 12, 'poll': 100, 'batch': 1024, 'ubatch': 32, 'n_gpu_layers': 94, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True} |
| 2.176 | 210.95 | 1792.2 | 0.286 | 4.7 | 6 | {'threads': 12, 'batch': 1024, 'ubatch': 32, 'n_gpu_layers': 94, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'cpu_tiled_mm': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True, 'vk_disable_mmvq': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.48 0.21 0.19
