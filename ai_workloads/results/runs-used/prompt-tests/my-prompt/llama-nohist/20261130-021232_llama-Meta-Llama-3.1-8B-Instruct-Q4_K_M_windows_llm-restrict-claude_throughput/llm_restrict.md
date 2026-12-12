# 20261130-021232_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 18.2 s; tokens: 7467 in, 1560 out (of which 586 thinking); cost: $0.0826 (API list price; billed to the Claude subscription)
- history: none; profile: none
- system prompt: runs/prompt-tests/prompts/my-prompt-v2.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| n_gpu_layers | 99 | 99 | 8B Q4_K_M (~4.9GB) fits fully in 12GB VRAM; partial offload drastically lowers tg throughput; all values >=33 are equivalent. |
| no_kv_offload | False | False | KV cache on host forces PCIe/CPU attention each token, severely reducing tg on a discrete GPU. |
| vk_prefer_host_memory | False | False | Only useful for UMA iGPUs; on a discrete RX 6750 XT host memory buffers would cripple bandwidth. |
| device | Vulkan0 | Vulkan0 | Only available device. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| load_mode | auto, none, mmap, mlock, mmap+mlock, dio | ['auto', 'none', 'mmap', 'dio'] | mlock variants risk failures from lock limits/permissions; load mode doesn't affect tg throughput. |

## Unchanged (full range): batch, cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, no_host, no_op_offload, poll, prio, repack, threads, ubatch, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
