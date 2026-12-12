# 20261121-162524_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 28.4 s; tokens: 21511 in, 2832 out (of which 1488 thinking); cost: $0.2178 (API list price; billed to the Claude subscription)
- history: runs/20261121-045310_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20iter-claude_throughput/warmup/trials.jsonl; profile: none
- system prompt: runs/prompt-tests/prompts/p1-evidence.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| device | Vulkan0 | Vulkan0 | Only value in the domain. |
| vk_disable_host_visible_vidmem | False | True | All high scorers (evals 7, 9, 12, 17: 1.83-2.09) have it true; every run with it false scored <=1.0 even with full offload (baseline 0.997, eval 19 0.90). |
| no_kv_offload | False | False | Every run with -nkvo collapsed (evals 3, 10, 18, 20: 0.11-0.37); eval 18 was otherwise a top config and got only 35.8 t/s. |
| vk_prefer_host_memory | False | False | All runs with it true scored 0.11-0.15 (evals 6, 11, 20); eval 11 had full offload and still got 14 t/s. The RX 6750 XT is a discrete GPU, not UMA. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| n_gpu_layers | 0..99 | 32..99 | Partial offload scored badly (eval 3 with ngl=5: 0.22). Assumes the 0.8B model has fewer than 32 layers (count not checked), so values >=32 all mean full offload; the 1.8-2.1x runs used ngl 87-99. |

## Unchanged (full range): batch, cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, load_mode, no_host, no_op_offload, poll, prio, repack, threads, ubatch, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_mmvq, vk_force_mmvq
