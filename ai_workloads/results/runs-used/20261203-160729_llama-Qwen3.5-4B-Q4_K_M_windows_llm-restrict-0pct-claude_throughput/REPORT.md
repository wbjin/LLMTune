# 20261203-160729_llama-Qwen3.5-4B-Q4_K_M_windows_llm-restrict-0pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Qwen3.5-4B-Q4_K_M.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 19 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, device, flash_attn, no_op_offload, no_host, load_mode, vk_disable_host_visible_vidmem, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): {'n_gpu_layers': 99, 'no_kv_offload': False, 'vk_prefer_host_memory': False, 'repack': True, 'cpu_tiled_mm': False, 'cpu_disable_fusion': False}
- space file: <project>/LLMTune/ai_workloads/runs/20261203-160729_llama-Qwen3.5-4B-Q4_K_M_windows_llm-restrict-0pct-claude_throughput/space.json; seeds: defaults + 0
- system knobs tuned: no
- LLM restrict: claude (claude-opus-5-5), LLM call 13.2 s, 7444 tokens in, 1375 out (not in the elapsed time below; see llm_restrict.md)
- budget: test-limit none, stop-after 3600.0s, budget-s 1800s (tuning time)

## Baseline

- source: measured at the start of this run: mean of 5/5 default-config trials, 106.2 s, not in the tuning time (baseline.json)
- gen   37.58 tok/s | prompt   1480.2 tok/s | TTFT  0.346 s |   26.6 ms/token | wall   20 s

## Progress

- evaluations executed: 125 ok, 30 failed/rejected, 29.8 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **2.193** (baseline = 1.000)
- changed vs default: {'vk_disable_f16': True, 'threads': 6, 'vk_disable_host_visible_vidmem': True, 'flash_attn': 'off', 'cpu_strict': True, 'poll': 79, 'cpu_mask': '0xFFFFFFFF', 'batch': 4096, 'load_mode': 'mmap', 'vk_disable_mmvq': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 1480.180 | 1554.225 | +5.0% (better) |
| tg_tps (tok/s, higher is better) | 37.579 | 82.425 | +119.3% (better) |
| ttft_s (s, lower is better) | 0.346 | 0.329 | -4.8% (better) |
| tpot_ms (ms, lower is better) | 26.611 | 12.132 | -54.4% (better) |
| wall_s (s, lower is better) | 20.003 | 11.414 | -42.9% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 2.193 | 82.43 | 1554.2 | 0.329 | 12.1 | 11 | {'vk_disable_f16': True, 'threads': 6, 'vk_disable_host_visible_vidmem': True, 'flash_attn': 'off', 'cpu_strict': True, 'poll': 79, 'cpu_mask': '0xFFFFFFFF', 'batch': 4096, 'load_mode': 'mmap', 'vk_disable_mmvq': True} |
| 2.193 | 82.40 | 1557.6 | 0.329 | 12.1 | 11 | {'vk_disable_f16': True, 'threads': 6, 'vk_disable_host_visible_vidmem': True, 'flash_attn': 'off', 'no_op_offload': True, 'poll': 79, 'cpu_mask': '0xFFFFFFFF', 'batch': 4096, 'load_mode': 'mmap', 'vk_disable_mmvq': True} |
| 2.192 | 82.37 | 1555.4 | 0.329 | 12.1 | 11 | {'vk_disable_f16': True, 'threads': 6, 'vk_disable_host_visible_vidmem': True, 'flash_attn': 'off', 'no_op_offload': True, 'poll': 79, 'batch': 4096, 'load_mode': 'mmap', 'vk_disable_mmvq': True} |
| 2.192 | 82.37 | 1559.4 | 0.328 | 12.1 | 11 | {'vk_disable_f16': True, 'threads': 6, 'vk_disable_host_visible_vidmem': True, 'flash_attn': 'off', 'no_op_offload': True, 'poll': 79, 'cpu_mask': '0xFFFFFFFF', 'batch': 1024, 'load_mode': 'mmap', 'vk_disable_mmvq': True} |
| 2.190 | 82.30 | 1449.3 | 0.353 | 12.2 | 11 | {'vk_disable_f16': True, 'threads': 6, 'vk_disable_host_visible_vidmem': True, 'flash_attn': 'off', 'no_op_offload': True, 'ubatch': 256, 'poll': 79, 'cpu_mask': '0xFFFFFFFF', 'batch': 4096, 'load_mode': 'mmap', 'vk_disable_mmvq': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.19 0.17 0.11
