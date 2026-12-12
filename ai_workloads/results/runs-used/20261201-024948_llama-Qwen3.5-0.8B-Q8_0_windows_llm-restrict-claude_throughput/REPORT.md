# 20261201-024948_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Qwen3.5-0.8B-Q8_0.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 21 knobs: threads, cpu_mask, cpu_strict, poll, prio, batch, ubatch, flash_attn, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_disable_host_visible_vidmem, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): {'n_gpu_layers': 99, 'no_kv_offload': False, 'vk_prefer_host_memory': False, 'device': 'Vulkan0'}
- space file: <project>/LLMTune/ai_workloads/runs/20261201-024948_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-claude_throughput/space.json; seeds: defaults + 0
- system knobs tuned: no
- LLM restrict: claude (claude-opus-5-5), LLM call 14.6 s, 7456 tokens in, 1303 out (not in the elapsed time below; see llm_restrict.md)
- budget: test-limit none, stop-after 3600.0s, budget-s 1800s (tuning time)

## Baseline

- source: measured at the start of this run: mean of 5/5 default-config trials, 44.6 s, not in the tuning time (baseline.json)
- gen   97.81 tok/s | prompt   6288.7 tok/s | TTFT  0.081 s |   10.2 ms/token | wall    8 s

## Progress

- evaluations executed: 273 ok, 58 failed/rejected, 29.8 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **2.176** (baseline = 1.000)
- changed vs default: {'cpu_strict': True, 'poll': 62, 'flash_attn': 'off', 'load_mode': 'none', 'threads': 19, 'vk_disable_mmvq': True, 'cpu_mask': '0xFFFF', 'vk_disable_f16': True, 'ubatch': 32, 'vk_disable_host_visible_vidmem': True, 'cpu_disable_fusion': True, 'no_op_offload': True, 'repack': False, 'no_host': True, 'batch': 512}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 6288.660 | 1802.134 | -71.3% (worse) |
| tg_tps (tok/s, higher is better) | 97.810 | 212.833 | +117.6% (better) |
| ttft_s (s, lower is better) | 0.081 | 0.284 | +249.0% (worse) |
| tpot_ms (ms, lower is better) | 10.224 | 4.699 | -54.0% (better) |
| wall_s (s, lower is better) | 8.369 | 5.681 | -32.1% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 2.176 | 212.83 | 1802.1 | 0.284 | 4.7 | 6 | {'cpu_strict': True, 'poll': 62, 'flash_attn': 'off', 'load_mode': 'none', 'threads': 19, 'vk_disable_mmvq': True, 'cpu_mask': '0xFFFF', 'vk_disable_f16': True, 'ubatch': 32, 'vk_disable_host_visible_vidmem': True, 'cpu_disable_fusion': True, 'no_op_offload': True, 'repack': False, 'no_host': True, 'batch': 512} |
| 2.174 | 212.68 | 1798.6 | 0.285 | 4.7 | 6 | {'cpu_strict': True, 'poll': 62, 'flash_attn': 'off', 'load_mode': 'none', 'threads': 19, 'cpu_mask': '0xFFFF', 'vk_disable_f16': True, 'ubatch': 32, 'vk_disable_host_visible_vidmem': True, 'cpu_disable_fusion': True, 'prio': '2', 'no_op_offload': True, 'repack': False, 'no_host': True, 'batch': 512} |
| 2.173 | 212.54 | 1795.8 | 0.285 | 4.7 | 6 | {'cpu_strict': True, 'poll': 37, 'flash_attn': 'off', 'load_mode': 'none', 'threads': 19, 'cpu_mask': '0xFFFF', 'vk_disable_f16': True, 'ubatch': 32, 'vk_disable_host_visible_vidmem': True, 'cpu_disable_fusion': True, 'prio': '2', 'no_op_offload': True, 'repack': False, 'no_host': True, 'batch': 512} |
| 2.172 | 212.44 | 1786.6 | 0.287 | 4.7 | 6 | {'cpu_strict': True, 'poll': 62, 'flash_attn': 'off', 'load_mode': 'none', 'threads': 7, 'cpu_mask': '0xFFFF', 'vk_disable_f16': True, 'ubatch': 32, 'vk_disable_host_visible_vidmem': True, 'cpu_disable_fusion': True, 'prio': '2', 'no_op_offload': True, 'repack': False, 'no_host': True, 'batch': 256} |
| 2.171 | 212.35 | 1801.3 | 0.284 | 4.7 | 6 | {'cpu_strict': True, 'poll': 62, 'flash_attn': 'off', 'load_mode': 'none', 'threads': 19, 'cpu_mask': '0xFFFF', 'vk_disable_f16': True, 'ubatch': 32, 'vk_disable_host_visible_vidmem': True, 'cpu_disable_fusion': True, 'prio': '1', 'no_op_offload': True, 'repack': False, 'no_host': True, 'batch': 512} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.23 0.18 0.18
