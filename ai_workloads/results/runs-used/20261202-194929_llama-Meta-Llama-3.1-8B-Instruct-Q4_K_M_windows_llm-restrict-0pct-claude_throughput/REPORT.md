# 20261202-194929_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-0pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 20 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, flash_attn, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_disable_host_visible_vidmem, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): {'n_gpu_layers': 99, 'device': 'Vulkan0', 'no_kv_offload': False, 'vk_prefer_host_memory': False, 'vk_disable_f16': False}
- space file: <project>/LLMTune/ai_workloads/runs/20261202-194929_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-0pct-claude_throughput/space.json; seeds: defaults + 0
- system knobs tuned: no
- LLM restrict: claude (claude-opus-5-5), LLM call 10.1 s, 7463 tokens in, 1049 out (not in the elapsed time below; see llm_restrict.md)
- budget: test-limit none, stop-after 3600.0s, budget-s 1800s (tuning time)

## Baseline

- source: measured at the start of this run: mean of 5/5 default-config trials, 82.4 s, not in the tuning time (baseline.json)
- gen   71.34 tok/s | prompt    749.9 tok/s | TTFT  0.683 s |   14.0 ms/token | wall   15 s

## Progress

- evaluations executed: 109 ok, 19 failed/rejected, 30.0 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **1.013** (baseline = 1.000)
- changed vs default: {'cpu_mask': '0xFFFF', 'poll': 100, 'prio': '1', 'ubatch': 256, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'repack': False, 'load_mode': 'none', 'cpu_tiled_mm': True, 'cpu_disable_fusion': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 749.942 | 382.093 | -49.1% (worse) |
| tg_tps (tok/s, higher is better) | 71.342 | 72.300 | +1.3% (better) |
| ttft_s (s, lower is better) | 0.683 | 1.340 | +96.3% (worse) |
| tpot_ms (ms, lower is better) | 14.017 | 13.831 | -1.3% (better) |
| wall_s (s, lower is better) | 15.260 | 17.127 | +12.2% (worse) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 1.013 | 72.30 | 382.1 | 1.340 | 13.8 | 17 | {'cpu_mask': '0xFFFF', 'poll': 100, 'prio': '1', 'ubatch': 256, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'repack': False, 'load_mode': 'none', 'cpu_tiled_mm': True, 'cpu_disable_fusion': True} |
| 1.013 | 72.29 | 389.3 | 1.315 | 13.8 | 17 | {'cpu_mask': '0xFFFF', 'poll': 100, 'prio': '1', 'batch': 512, 'ubatch': 256, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'repack': False, 'load_mode': 'none', 'cpu_tiled_mm': True, 'cpu_disable_fusion': True} |
| 1.013 | 72.29 | 389.0 | 1.316 | 13.8 | 17 | {'cpu_mask': '0x5555', 'poll': 100, 'prio': '1', 'ubatch': 256, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'repack': False, 'load_mode': 'none', 'cpu_disable_fusion': True} |
| 1.013 | 72.29 | 388.7 | 1.317 | 13.8 | 17 | {'cpu_mask': '0xFFFF', 'ubatch': 256, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'repack': False, 'load_mode': 'none', 'cpu_tiled_mm': True, 'cpu_disable_fusion': True} |
| 1.013 | 72.29 | 389.2 | 1.315 | 13.8 | 17 | {'cpu_mask': '0xFFFF', 'poll': 100, 'ubatch': 256, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'repack': False, 'load_mode': 'none', 'cpu_tiled_mm': True, 'cpu_disable_fusion': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.04 0.11 0.17
