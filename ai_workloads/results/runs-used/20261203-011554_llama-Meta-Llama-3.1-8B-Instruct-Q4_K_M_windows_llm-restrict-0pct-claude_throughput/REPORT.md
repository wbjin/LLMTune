# 20261203-011554_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-0pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 21 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, flash_attn, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_disable_host_visible_vidmem, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): {'n_gpu_layers': 99, 'device': 'Vulkan0', 'no_kv_offload': False, 'vk_prefer_host_memory': False}
- space file: <project>/LLMTune/ai_workloads/runs/20261203-011554_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-0pct-claude_throughput/space.json; seeds: defaults + 0
- system knobs tuned: no
- LLM restrict: claude (claude-opus-5-5), LLM call 10.1 s, 7463 tokens in, 1041 out (not in the elapsed time below; see llm_restrict.md)
- budget: test-limit none, stop-after 3600.0s, budget-s 1800s (tuning time)

## Baseline

- source: measured at the start of this run: mean of 5/5 default-config trials, 83.4 s, not in the tuning time (baseline.json)
- gen   68.98 tok/s | prompt    750.0 tok/s | TTFT  0.683 s |   14.5 ms/token | wall   15 s

## Progress

- evaluations executed: 96 ok, 16 failed/rejected, 29.9 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **1.049** (baseline = 1.000)
- changed vs default: {'threads': 8, 'cpu_mask': '0x5555', 'poll': 46, 'ubatch': 64, 'flash_attn': 'off', 'repack': False}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 749.961 | 303.674 | -59.5% (worse) |
| tg_tps (tok/s, higher is better) | 68.984 | 72.351 | +4.9% (better) |
| ttft_s (s, lower is better) | 0.683 | 1.686 | +147.0% (worse) |
| tpot_ms (ms, lower is better) | 14.496 | 13.822 | -4.7% (better) |
| wall_s (s, lower is better) | 15.443 | 20.611 | +33.5% (worse) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 1.049 | 72.35 | 303.7 | 1.686 | 13.8 | 21 | {'threads': 8, 'cpu_mask': '0x5555', 'poll': 46, 'ubatch': 64, 'flash_attn': 'off', 'repack': False} |
| 1.049 | 72.34 | 303.4 | 1.688 | 13.8 | 21 | {'threads': 8, 'cpu_mask': '0x5555', 'poll': 46, 'ubatch': 64, 'flash_attn': 'off', 'repack': False, 'cpu_tiled_mm': True} |
| 1.048 | 72.33 | 302.8 | 1.691 | 13.8 | 21 | {'threads': 8, 'cpu_mask': '0x5555', 'poll': 46, 'prio': '2', 'ubatch': 64, 'flash_attn': 'off', 'repack': False} |
| 1.048 | 72.32 | 302.9 | 1.691 | 13.8 | 21 | {'threads': 8, 'cpu_mask': '0x5555', 'poll': 26, 'ubatch': 64, 'flash_attn': 'off'} |
| 1.048 | 72.32 | 302.4 | 1.693 | 13.8 | 21 | {'threads': 8, 'cpu_mask': '0x5555', 'poll': 26, 'ubatch': 64, 'flash_attn': 'off', 'no_host': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.20 0.19 0.21
