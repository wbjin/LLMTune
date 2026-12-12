# 20261201-102626_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20+30pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Qwen3.5-0.8B-Q8_0.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 17 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, flash_attn, no_op_offload, no_host, load_mode, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): {'vk_disable_host_visible_vidmem': True, 'vk_prefer_host_memory': False, 'no_kv_offload': False, 'n_gpu_layers': 99, 'device': 'Vulkan0', 'repack': True, 'cpu_tiled_mm': False, 'cpu_disable_fusion': False}
- space file: <project>/LLMTune/ai_workloads/runs/20261201-102626_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20+30pct-claude_throughput/space_2.json; seeds: defaults + 1
- system knobs tuned: no
- LLM restrict: claude (claude-opus-5-5), LLM call 19.3 s, 44836 tokens in, 2022 out (not in the elapsed time below; see llm_restrict.md)
- budget: test-limit none, stop-after 3600.0s, budget-s 1800s (tuning time)

## Baseline

- source: <project>/LLMTune/ai_workloads/runs/20261201-102626_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20+30pct-claude_throughput/warmup/baseline.json (in-run baseline run, mean of 5 trials)
- gen   95.93 tok/s | prompt   6217.5 tok/s | TTFT  0.082 s |   10.4 ms/token | wall    9 s

## Progress

- evaluations executed: 235 ok, 36 failed/rejected, 20.6 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **2.188** (baseline = 1.000)
- changed vs default: {'vk_disable_host_visible_vidmem': True, 'threads': 21, 'cpu_mask': '0x55555555', 'cpu_strict': True, 'prio': '2', 'batch': 64, 'ubatch': 32, 'flash_attn': 'off', 'load_mode': 'mlock'}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 6217.546 | 1739.653 | -72.0% (worse) |
| tg_tps (tok/s, higher is better) | 95.929 | 209.890 | +118.8% (better) |
| ttft_s (s, lower is better) | 0.082 | 0.294 | +257.4% (worse) |
| tpot_ms (ms, lower is better) | 10.424 | 4.764 | -54.3% (better) |
| wall_s (s, lower is better) | 8.509 | 5.886 | -30.8% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 2.188 | 209.89 | 1739.7 | 0.294 | 4.8 | 6 | {'vk_disable_host_visible_vidmem': True, 'threads': 21, 'cpu_mask': '0x55555555', 'cpu_strict': True, 'prio': '2', 'batch': 64, 'ubatch': 32, 'flash_attn': 'off', 'load_mode': 'mlock'} |
| 2.187 | 209.79 | 1739.6 | 0.294 | 4.8 | 6 | {'vk_disable_host_visible_vidmem': True, 'threads': 21, 'cpu_mask': '0xFFFFFFFF', 'cpu_strict': True, 'poll': 97, 'prio': '2', 'batch': 64, 'ubatch': 32, 'flash_attn': 'off', 'no_op_offload': True, 'load_mode': 'mlock'} |
| 2.187 | 209.77 | 1751.3 | 0.292 | 4.8 | 6 | {'vk_disable_host_visible_vidmem': True, 'threads': 21, 'cpu_mask': '0x55555555', 'poll': 68, 'prio': '2', 'batch': 64, 'ubatch': 32, 'flash_attn': 'off', 'load_mode': 'mmap+mlock', 'vk_disable_f16': True} |
| 2.186 | 209.74 | 1773.6 | 0.289 | 4.8 | 6 | {'vk_disable_host_visible_vidmem': True, 'threads': 12, 'cpu_mask': '0x55555555', 'cpu_strict': True, 'prio': '2', 'batch': 512, 'ubatch': 32, 'flash_attn': 'off', 'load_mode': 'mlock'} |
| 2.180 | 209.17 | 1732.5 | 0.296 | 4.8 | 6 | {'vk_disable_host_visible_vidmem': True, 'cpu_mask': '0x55555555', 'cpu_strict': True, 'prio': '2', 'batch': 64, 'ubatch': 32, 'flash_attn': 'off', 'load_mode': 'mlock'} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.39 0.24 0.14
