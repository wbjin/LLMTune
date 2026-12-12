# 20261130-023331_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 22.0 s; tokens: 21813 in, 2065 out (of which 826 thinking); cost: $0.2026 (API list price; billed to the Claude subscription)
- history: runs/20261121-045310_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20iter-claude_throughput/warmup/trials.jsonl; profile: none
- system prompt: runs/prompt-tests/prompts/my-prompt.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| no_kv_offload | False | False | Host KV cache dropped tg to ~35 t/s (0.36x) in evals 10 and 18; GPU has ample VRAM for KV of a 0.8B model. |
| vk_prefer_host_memory | False | False | Discrete RX 6750 XT; preferring host memory collapsed tg to 11-14 t/s (evals 6, 11, 20). |
| vk_disable_host_visible_vidmem | False | True | All top runs (178-204 t/s) had this on; fully-offloaded runs with it off reached only 88-97 t/s. Consistent ~2x gain. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| n_gpu_layers | 0..99 | 48..99 | 0.8B Q8 model fits entirely in 12GB VRAM; partial offload (5-51 layers) gave 0.15-0.22x. Values >= layer count give full offload. |

## Unchanged (full range): batch, cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, device, flash_attn, load_mode, no_host, no_op_offload, poll, prio, repack, threads, ubatch, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_mmvq, vk_force_mmvq
