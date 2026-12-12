# 20261130-024132_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 16.4 s; tokens: 21451 in, 1554 out (of which 1044 thinking); cost: $0.1923 (API list price; billed to the Claude subscription)
- history: runs/20261121-045310_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20iter-claude_throughput/warmup/trials.jsonl; profile: none
- system prompt: runs/prompt-tests/prompts/p2-disasters.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| vk_disable_host_visible_vidmem | False | True | Every run near 1.8-2.1x had this set; runs without it stayed at baseline or below (eval 19: 0.90). |
| no_kv_offload | False | False | Keeping the KV cache on the host cut tg to about 35 t/s (0.35-0.37x) in evals 10 and 18. |
| vk_prefer_host_memory | False | False | Preferring host memory cut tg to 10-14 t/s (about 0.1-0.15x) on this discrete GPU. |
| device | Vulkan0 | Vulkan0 | Only one device is available. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| n_gpu_layers | 0..99 | 32..99 | A 0.8B model has fewer than 32 layers, so this range is full offload. Partial offload (ngl 5-14) scored about 0.2x. |
| batch | 32..4096 (pow2) | 2048..4096 | Batch size barely affects tg with a 512-token prompt. Keeping it at 2048 or more means ubatch can never exceed batch, which caused many failed evals. |

## Unchanged (full range): cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, load_mode, no_host, no_op_offload, poll, prio, repack, threads, ubatch, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_mmvq, vk_force_mmvq
