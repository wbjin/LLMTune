# 20261203-185157_llama-Qwen3.5-4B-Q4_K_M_windows_llm-restrict-20pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Qwen3.5-4B-Q4_K_M.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 21 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, device, flash_attn, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_disable_host_visible_vidmem, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): {'n_gpu_layers': 99, 'no_kv_offload': False, 'vk_prefer_host_memory': False, 'vk_disable_f16': False}
- space file: <project>/LLMTune/ai_workloads/runs/20261203-185157_llama-Qwen3.5-4B-Q4_K_M_windows_llm-restrict-20pct-claude_throughput/space.json; seeds: defaults + 1
- system knobs tuned: no
- LLM restrict: claude (claude-opus-5-5), LLM call 18.9 s, 16791 tokens in, 1896 out (not in the elapsed time below; see llm_restrict.md)
- budget: test-limit none, stop-after 3600.0s, budget-s 1800s (tuning time)

## Baseline

- source: <project>/LLMTune/ai_workloads/runs/20261203-185157_llama-Qwen3.5-4B-Q4_K_M_windows_llm-restrict-20pct-claude_throughput/warmup/baseline.json (in-run baseline run, mean of 5 trials)
- gen   37.53 tok/s | prompt   1479.7 tok/s | TTFT  0.346 s |   26.6 ms/token | wall   22 s

## Progress

- evaluations executed: 83 ok, 15 failed/rejected, 23.6 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **2.201** (baseline = 1.000)
- changed vs default: {'vk_disable_mmvq': True, 'batch': 256, 'cpu_tiled_mm': True, 'load_mode': 'mmap', 'threads': 14, 'prio': '2', 'cpu_disable_fusion': True, 'cpu_mask': '0xFFFF', 'vk_disable_host_visible_vidmem': True, 'no_op_offload': True, 'flash_attn': 'on', 'repack': False, 'ubatch': 32, 'poll': 2}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 1479.714 | 601.935 | -59.3% (worse) |
| tg_tps (tok/s, higher is better) | 37.529 | 82.583 | +120.1% (better) |
| ttft_s (s, lower is better) | 0.346 | 0.851 | +145.8% (worse) |
| tpot_ms (ms, lower is better) | 26.646 | 12.109 | -54.6% (better) |
| wall_s (s, lower is better) | 21.829 | 15.497 | -29.0% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 2.201 | 82.58 | 601.9 | 0.851 | 12.1 | 15 | {'vk_disable_mmvq': True, 'batch': 256, 'cpu_tiled_mm': True, 'load_mode': 'mmap', 'threads': 14, 'prio': '2', 'cpu_disable_fusion': True, 'cpu_mask': '0xFFFF', 'vk_disable_host_visible_vidmem': True, 'no_op_offload': True, 'flash_attn': 'on', 'repack': False, 'ubatch': 32, 'poll': 2} |
| 2.198 | 82.48 | 602.3 | 0.850 | 12.1 | 16 | {'vk_disable_mmvq': True, 'cpu_tiled_mm': True, 'load_mode': 'mmap', 'threads': 14, 'prio': '2', 'cpu_disable_fusion': True, 'cpu_mask': '0xFFFF', 'vk_disable_host_visible_vidmem': True, 'no_op_offload': True, 'flash_attn': 'on', 'repack': False, 'ubatch': 32, 'poll': 2} |
| 2.198 | 82.48 | 603.0 | 0.849 | 12.1 | 15 | {'vk_disable_mmvq': True, 'cpu_tiled_mm': True, 'load_mode': 'mmap', 'threads': 25, 'prio': '2', 'cpu_disable_fusion': True, 'cpu_mask': '0xFFFF', 'vk_disable_host_visible_vidmem': True, 'no_op_offload': True, 'flash_attn': 'on', 'repack': False, 'ubatch': 32, 'poll': 93} |
| 2.197 | 82.46 | 602.1 | 0.850 | 12.1 | 16 | {'vk_disable_mmvq': True, 'batch': 256, 'cpu_tiled_mm': True, 'load_mode': 'mmap', 'threads': 14, 'prio': '2', 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True, 'no_op_offload': True, 'repack': False, 'ubatch': 32, 'poll': 2} |
| 2.197 | 82.46 | 602.3 | 0.850 | 12.1 | 16 | {'vk_disable_mmvq': True, 'batch': 256, 'cpu_tiled_mm': True, 'load_mode': 'mmap+mlock', 'threads': 14, 'prio': '2', 'cpu_disable_fusion': True, 'cpu_mask': '0xFFFF', 'vk_disable_host_visible_vidmem': True, 'no_op_offload': True, 'flash_attn': 'on', 'repack': False, 'ubatch': 32, 'poll': 2} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.14 0.14 0.29
