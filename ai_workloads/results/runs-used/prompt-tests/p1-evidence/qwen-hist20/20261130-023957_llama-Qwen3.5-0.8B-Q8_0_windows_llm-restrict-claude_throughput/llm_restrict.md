# 20261130-023957_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 23.0 s; tokens: 21511 in, 2200 out (of which 1606 thinking); cost: $0.2052 (API list price; billed to the Claude subscription)
- history: runs/20261121-045310_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20iter-claude_throughput/warmup/trials.jsonl; profile: none
- system prompt: runs/prompt-tests/prompts/p1-evidence.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| no_kv_offload | False | False | Every run with -nkvo on scored poorly: tg 35.8 (eval 18), 34.6 (eval 10), 22 (eval 3) and 10.7 (eval 20). The good GPU runs without it reached 178-204. |
| vk_prefer_host_memory | False | False | Every run with it on collapsed to 10-14 tg tps: evals 6, 11 and 20. Eval 11 also had KV offload on, so the drop comes from this setting. The card is a discrete RX 6750 XT, not a shared-memory iGPU. |
| vk_disable_host_visible_vidmem | False | True | With it on, full-offload runs reached 178-204 tg (evals 7, 9, 12, 17), and eval 9 had no_host off. With it off they stayed at 87-97 (baseline eval 1, and eval 19 even with no_host on). This setting is what doubles the score. |
| n_gpu_layers | 99 | 99 | The 0.8B model fits easily in 11.4 GiB of free VRAM, and every value at or above the layer count behaves the same (eval 17 at 87 layers was the best run). The partial-offload run (eval 3, 5 layers) dropped to 22 tg. |
| device | Vulkan0 | Vulkan0 | This is the only allowed value. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|

## Unchanged (full range): batch, cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, load_mode, no_host, no_op_offload, poll, prio, repack, threads, ubatch, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_mmvq, vk_force_mmvq
