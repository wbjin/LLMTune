# 20261121-162251_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 25.1 s; tokens: 20655 in, 2318 out (of which 1044 thinking); cost: $0.2002 (API list price; billed to the Claude subscription)
- history: runs/20261121-035009_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-20iter-claude_throughput/warmup/trials.jsonl; profile: none
- system prompt: runs/prompt-tests/prompts/p0-current.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| device | Vulkan0 | Vulkan0 | Only allowed value. |
| vk_prefer_host_memory | False | False | Discrete RX 6750 XT: placing buffers in host memory forces weight reads over PCIe, which is catastrophic for tg (previous runs scored ~0.04-0.07). |
| no_kv_offload | False | False | KV cache on host forces CPU attention plus per-layer GPU<->CPU syncs for every token. The model fits easily in VRAM, so this cannot improve tg. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| n_gpu_layers | 0..99 | 33..99 | Llama-3.1-8B has 32 layers + output; values >=33 all mean full offload. Partial offload puts layers on the CPU (DDR4, ~8x lower bandwidth) and was ~15-25x slower in previous runs. |

## Unchanged (full range): batch, cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, load_mode, no_host, no_op_offload, poll, prio, repack, threads, ubatch, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
