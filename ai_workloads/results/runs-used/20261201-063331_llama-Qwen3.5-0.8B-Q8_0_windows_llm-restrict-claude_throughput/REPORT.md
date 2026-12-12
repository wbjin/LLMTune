# 20261201-063331_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Qwen3.5-0.8B-Q8_0.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 21 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, flash_attn, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_disable_host_visible_vidmem, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): {'n_gpu_layers': 99, 'no_kv_offload': False, 'vk_prefer_host_memory': False, 'device': 'Vulkan0'}
- space file: <project>/LLMTune/ai_workloads/runs/20261201-063331_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-claude_throughput/space.json; seeds: defaults + 0
- system knobs tuned: no
- LLM restrict: claude (claude-opus-5-5), LLM call 9.4 s, 7454 tokens in, 799 out (not in the elapsed time below; see llm_restrict.md)
- budget: test-limit none, stop-after 3600.0s, budget-s 1800s (tuning time)

## Baseline

- source: measured at the start of this run: mean of 5/5 default-config trials, 44.4 s, not in the tuning time (baseline.json)
- gen   97.98 tok/s | prompt   6294.2 tok/s | TTFT  0.081 s |   10.2 ms/token | wall    8 s

## Progress

- evaluations executed: 247 ok, 39 failed/rejected, 29.9 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **2.171** (baseline = 1.000)
- changed vs default: {'poll': 48, 'prio': '1', 'ubatch': 32, 'flash_attn': 'off', 'repack': False, 'load_mode': 'dio', 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 6294.234 | 1799.781 | -71.4% (worse) |
| tg_tps (tok/s, higher is better) | 97.979 | 212.738 | +117.1% (better) |
| ttft_s (s, lower is better) | 0.081 | 0.284 | +249.7% (worse) |
| tpot_ms (ms, lower is better) | 10.206 | 4.701 | -53.9% (better) |
| wall_s (s, lower is better) | 8.329 | 5.669 | -31.9% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 2.171 | 212.74 | 1799.8 | 0.284 | 4.7 | 6 | {'poll': 48, 'prio': '1', 'ubatch': 32, 'flash_attn': 'off', 'repack': False, 'load_mode': 'dio', 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True} |
| 2.168 | 212.40 | 1785.3 | 0.287 | 4.7 | 6 | {'poll': 99, 'prio': '1', 'ubatch': 32, 'flash_attn': 'off', 'repack': False, 'load_mode': 'mlock', 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True} |
| 2.164 | 212.06 | 1798.7 | 0.285 | 4.7 | 6 | {'poll': 99, 'ubatch': 32, 'flash_attn': 'off', 'repack': False, 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True} |
| 2.163 | 211.98 | 1798.3 | 0.285 | 4.7 | 6 | {'threads': 7, 'cpu_mask': '0xFFFF', 'poll': 99, 'ubatch': 32, 'flash_attn': 'off', 'repack': False, 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True} |
| 2.163 | 211.97 | 1792.7 | 0.286 | 4.7 | 6 | {'threads': 23, 'poll': 48, 'prio': '1', 'ubatch': 32, 'flash_attn': 'off', 'repack': False, 'load_mode': 'dio', 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_f16': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.15 0.17 0.17
