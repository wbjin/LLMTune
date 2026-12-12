# 20261203-074156_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-0pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 22 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, device, flash_attn, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_disable_host_visible_vidmem, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): {'n_gpu_layers': 99, 'no_kv_offload': False, 'vk_prefer_host_memory': False}
- space file: <project>/LLMTune/ai_workloads/runs/20261203-074156_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-0pct-claude_throughput/space.json; seeds: defaults + 0
- system knobs tuned: no
- LLM restrict: claude (claude-opus-5-5), LLM call 12.7 s, 7464 tokens in, 1366 out (not in the elapsed time below; see llm_restrict.md)
- budget: test-limit none, stop-after 7200.0s, budget-s 3600s (tuning time)

## Baseline

- source: measured at the start of this run: mean of 5/5 default-config trials, 83.9 s, not in the tuning time (baseline.json)
- gen   68.94 tok/s | prompt    750.1 tok/s | TTFT  0.683 s |   14.5 ms/token | wall   16 s

## Progress

- evaluations executed: 190 ok, 35 failed/rejected, 60.1 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **1.049** (baseline = 1.000)
- changed vs default: {'threads': 32, 'cpu_strict': True, 'poll': 66, 'prio': '1', 'batch': 512, 'ubatch': 64, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'repack': False, 'load_mode': 'mmap+mlock'}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 750.061 | 303.149 | -59.6% (worse) |
| tg_tps (tok/s, higher is better) | 68.940 | 72.326 | +4.9% (better) |
| ttft_s (s, lower is better) | 0.683 | 1.689 | +147.4% (worse) |
| tpot_ms (ms, lower is better) | 14.505 | 13.826 | -4.7% (better) |
| wall_s (s, lower is better) | 15.530 | 20.879 | +34.4% (worse) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 1.049 | 72.33 | 303.1 | 1.689 | 13.8 | 21 | {'threads': 32, 'cpu_strict': True, 'poll': 66, 'prio': '1', 'batch': 512, 'ubatch': 64, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'repack': False, 'load_mode': 'mmap+mlock'} |
| 1.049 | 72.32 | 302.9 | 1.691 | 13.8 | 21 | {'threads': 21, 'cpu_strict': True, 'poll': 52, 'prio': '1', 'batch': 128, 'ubatch': 64, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'repack': False, 'load_mode': 'mmap+mlock'} |
| 1.049 | 72.32 | 302.4 | 1.693 | 13.8 | 21 | {'threads': 32, 'cpu_mask': '0x55555555', 'cpu_strict': True, 'poll': 66, 'prio': '2', 'batch': 512, 'ubatch': 64, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'repack': False, 'load_mode': 'mmap+mlock'} |
| 1.049 | 72.32 | 303.4 | 1.688 | 13.8 | 21 | {'threads': 32, 'cpu_strict': True, 'poll': 66, 'prio': '1', 'batch': 512, 'ubatch': 64, 'flash_attn': 'off', 'repack': False, 'load_mode': 'mmap+mlock'} |
| 1.049 | 72.31 | 303.0 | 1.690 | 13.8 | 21 | {'threads': 29, 'poll': 66, 'prio': '1', 'batch': 512, 'ubatch': 64, 'flash_attn': 'off', 'no_op_offload': True, 'no_host': True, 'repack': False, 'load_mode': 'mmap+mlock'} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.09 0.08 0.09
