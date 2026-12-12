# 20261202-045946_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_linux-desktop_llm-restrict-0pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

## Setup

- objective: `throughput`: score = tg_tps / baseline tg_tps (1.0 = baseline, higher is better)
- workload: llama bench, model Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf: prompt-processing test (512 prompt tokens) and token-generation test (128 generated tokens), context depth 0, 5 repetitions each, 0s delay between tests
- search space: 21 knobs: threads, cpu_mask, cpu_strict, poll, batch, ubatch, device, flash_attn, no_op_offload, no_host, repack, load_mode, cpu_tiled_mm, cpu_disable_fusion, vk_disable_host_visible_vidmem, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_async, vk_disable_mmvq, vk_force_mmvq
- pinned (every evaluation): {'n_gpu_layers': 99, 'no_kv_offload': False}
- space file: /home/USER/cloud/School/CSE592/final_project/LLMTune/ai_workloads/runs/20261202-045946_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_linux-desktop_llm-restrict-0pct-claude_throughput/space.json; seeds: defaults + 0
- system knobs tuned: no
- LLM restrict: claude (claude-opus-5-5), LLM call 13.0 s, 7127 tokens in, 1293 out (not in the elapsed time below; see llm_restrict.md)
- budget: test-limit none, stop-after 3600.0s, budget-s 1800s (tuning time)

## Baseline

- source: measured at the start of this run: mean of 5/5 default-config trials, 64.8 s, not in the tuning time (baseline.json)
- gen   77.53 tok/s | prompt   1055.5 tok/s | TTFT  0.485 s |   12.9 ms/token | wall   12 s

## Progress

- evaluations executed: 123 ok, 53 failed/rejected, 30.1 min elapsed
- (OpenTuner's own test count also includes duplicate requests, which are answered from its database and not re-run)

## Best so far vs baseline

- score: **1.016** (baseline = 1.000)
- changed vs default: {'vk_disable_mmvq': True, 'no_op_offload': True, 'ubatch': 256, 'batch': 4096, 'cpu_disable_fusion': True, 'repack': False, 'load_mode': 'dio', 'vk_disable_graph_optimize': True, 'cpu_mask': '0xFFFFFFFF', 'threads': 4, 'poll': 94}

| metric | baseline | best | change |
|---|---|---|---|
| pp_tps (tok/s, higher is better) | 1055.548 | 514.231 | -51.3% (worse) |
| tg_tps (tok/s, higher is better) | 77.528 | 78.781 | +1.6% (better) |
| ttft_s (s, lower is better) | 0.485 | 0.996 | +105.3% (worse) |
| tpot_ms (ms, lower is better) | 12.899 | 12.693 | -1.6% (better) |
| wall_s (s, lower is better) | 12.218 | 15.104 | +23.6% (worse) |

## Top 5 evaluations

| score | gen tok/s | prompt tok/s | TTFT s | ms/token | wall s | changed vs default |
|---|---|---|---|---|---|---|
| 1.016 | 78.78 | 514.2 | 0.996 | 12.7 | 15 | {'vk_disable_mmvq': True, 'no_op_offload': True, 'ubatch': 256, 'batch': 4096, 'cpu_disable_fusion': True, 'repack': False, 'load_mode': 'dio', 'vk_disable_graph_optimize': True, 'cpu_mask': '0xFFFFFFFF', 'threads': 4, 'poll': 94} |
| 1.016 | 78.77 | 526.7 | 0.972 | 12.7 | 15 | {'vk_disable_mmvq': True, 'no_op_offload': True, 'ubatch': 256, 'batch': 4096, 'cpu_disable_fusion': True, 'repack': False, 'load_mode': 'dio', 'cpu_mask': '0xFFFF', 'threads': 4, 'poll': 95} |
| 1.016 | 78.77 | 527.3 | 0.971 | 12.7 | 15 | {'vk_disable_mmvq': True, 'no_op_offload': True, 'ubatch': 256, 'batch': 4096, 'repack': False, 'load_mode': 'dio', 'cpu_mask': '0xFFFF', 'threads': 4, 'poll': 95} |
| 1.016 | 78.76 | 527.5 | 0.971 | 12.7 | 15 | {'vk_disable_mmvq': True, 'no_op_offload': True, 'ubatch': 256, 'batch': 4096, 'repack': False, 'load_mode': 'dio', 'cpu_mask': '0xFF00FF', 'threads': 4, 'poll': 95} |
| 1.016 | 78.76 | 522.6 | 0.980 | 12.7 | 15 | {'vk_disable_mmvq': True, 'no_op_offload': True, 'ubatch': 256, 'batch': 4096, 'cpu_disable_fusion': True, 'repack': False, 'load_mode': 'dio', 'cpu_mask': '0xFFFF', 'threads': 15, 'poll': 95} |

## Run conditions (at start)

- load average before (1/5/15 min): 0.90 2.08 1.84
