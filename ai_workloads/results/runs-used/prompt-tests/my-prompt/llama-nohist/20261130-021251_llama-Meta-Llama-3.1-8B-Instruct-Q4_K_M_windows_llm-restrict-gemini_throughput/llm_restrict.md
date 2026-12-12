# 20261130-021251_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-gemini_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: gemini, requested gemini-3.6-flash, answered by gemini-3.6-flash
- LLM wall time: 39.6 s; tokens: 4807 in, 1938 out (of which 1733 thinking); cost: $0.0000 (free tier)
- history: none; profile: none
- system prompt: runs/prompt-tests/prompts/my-prompt-v2.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| device | Vulkan0 | Vulkan0 | Only valid Vulkan device on system. |
| n_gpu_layers | 99 | 99 | The 8B model easily fits into 12GB VRAM; full GPU offloading maximizes throughput. |
| no_kv_offload | False | False | Offloading KV cache to GPU memory avoids slow host RAM access during generation. |
| vk_prefer_host_memory | False | False | Preferring host RAM on a discrete GPU drastically reduces memory bandwidth. |
| no_op_offload | False | False | Disabling GPU operation offloading forces CPU execution and degrades overall speed. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| threads | 1..32 | 2..16 | GPU-heavy execution requires moderate host CPU threads for submission without context-switch overhead. |

## Unchanged (full range): batch, cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, load_mode, no_host, poll, prio, repack, ubatch, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
