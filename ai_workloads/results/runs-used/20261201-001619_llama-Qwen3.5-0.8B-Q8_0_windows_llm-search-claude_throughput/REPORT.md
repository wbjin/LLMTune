# 20261201-001619_llama-Qwen3.5-0.8B-Q8_0_windows_llm-search-claude_throughput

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

- source: measured at the start of this run: mean of 5/5 default-config trials, 44.5 s, not in the tuning time (baseline.json)
- gen   97.77 tok/s | prompt   6284.0 tok/s | TTFT  0.081 s |   10.2 ms/token | wall    8 s

## Progress

- evaluations executed: 105 ok, 31 failed/rejected, 30.0 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **2.144** (baseline = 1.000)
- changed vs default: {'threads': 8, 'cpu_mask': '0x5555', 'cpu_strict': True, 'poll': 100, 'prio': '2', 'batch': 1024, 'n_gpu_layers': 82, 'flash_attn': 'off', 'repack': False, 'load_mode': 'none', 'vk_disable_host_visible_vidmem': True, 'vk_disable_mmvq': True}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 6283.956 | 6511.527 | +3.6% (better) |
| tg_tps (tok/s, higher is better) | 97.772 | 209.672 | +114.4% (better) |
| ttft_s (s, lower is better) | 0.081 | 0.079 | -3.5% (better) |
| tpot_ms (ms, lower is better) | 10.228 | 4.769 | -53.4% (better) |
| wall_s (s, lower is better) | 8.355 | 4.532 | -45.8% (better) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 2.144 | 209.67 | 6511.5 | 0.079 | 4.8 | 5 | {'threads': 8, 'cpu_mask': '0x5555', 'cpu_strict': True, 'poll': 100, 'prio': '2', 'batch': 1024, 'n_gpu_layers': 82, 'flash_attn': 'off', 'repack': False, 'load_mode': 'none', 'vk_disable_host_visible_vidmem': True, 'vk_disable_mmvq': True} |
| 2.143 | 209.55 | 6520.9 | 0.079 | 4.8 | 5 | {'poll': 100, 'prio': '2', 'batch': 1024, 'n_gpu_layers': 82, 'flash_attn': 'off', 'repack': False, 'load_mode': 'none', 'vk_disable_host_visible_vidmem': True, 'vk_disable_mmvq': True} |
| 2.143 | 209.48 | 6502.8 | 0.079 | 4.8 | 4 | {'poll': 100, 'prio': '2', 'batch': 4096, 'n_gpu_layers': 82, 'flash_attn': 'off', 'repack': False, 'load_mode': 'none', 'cpu_disable_fusion': True, 'vk_disable_host_visible_vidmem': True, 'vk_disable_mmvq': True} |
| 2.141 | 209.33 | 6508.0 | 0.079 | 4.8 | 5 | {'threads': 10, 'cpu_mask': '0x5555', 'cpu_strict': True, 'poll': 100, 'prio': '2', 'batch': 1024, 'n_gpu_layers': 82, 'flash_attn': 'off', 'repack': False, 'load_mode': 'none', 'vk_disable_host_visible_vidmem': True, 'vk_disable_mmvq': True} |
| 2.138 | 209.04 | 6500.9 | 0.079 | 4.8 | 4 | {'prio': '2', 'n_gpu_layers': 82, 'flash_attn': 'off', 'repack': False, 'load_mode': 'none', 'vk_disable_host_visible_vidmem': True, 'vk_disable_mmvq': True} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.06 0.15 0.17
