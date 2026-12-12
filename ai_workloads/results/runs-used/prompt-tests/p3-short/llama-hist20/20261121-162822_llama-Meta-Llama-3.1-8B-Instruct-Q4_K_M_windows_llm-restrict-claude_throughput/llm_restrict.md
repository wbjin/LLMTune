# 20261121-162822_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 10.7 s; tokens: 20443 in, 875 out (of which 454 thinking); cost: $0.1713 (API list price; billed to the Claude subscription)
- history: runs/20261121-035009_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-20iter-claude_throughput/warmup/trials.jsonl; profile: none
- system prompt: runs/prompt-tests/prompts/p3-short.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| device | Vulkan0 | Vulkan0 | Only one device is available. |
| vk_prefer_host_memory | False | False | The RX 6750 XT is a discrete GPU. Keeping weights in host memory means they go over PCIe, and every trial with this on scored under 0.07. |
| no_kv_offload | False | False | Keeping the KV cache on the host forces attention to run on the CPU plus a host-GPU sync for every token. That slows token generation when the whole model fits in 12 GB of VRAM. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| n_gpu_layers | 0..99 | 33..99 | The Llama-3.1-8B Q4_K_M model has 32 layers plus the output layer, about 4.9 GB, so it fits fully in VRAM. Partial offload dropped speed to about 4 tokens/s, versus about 66 with full offload. |

## Unchanged (full range): batch, cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, load_mode, no_host, no_op_offload, poll, prio, repack, threads, ubatch, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
