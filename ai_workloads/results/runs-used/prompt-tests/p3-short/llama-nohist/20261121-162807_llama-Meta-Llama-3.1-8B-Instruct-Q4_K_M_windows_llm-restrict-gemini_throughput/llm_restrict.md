# 20261121-162807_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-gemini_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: gemini, requested gemini-3.6-flash, answered by gemini-3.6-flash
- LLM wall time: 14.2 s; tokens: 4513 in, 1648 out (of which 1215 thinking); cost: $0.0000 (free tier)
- history: none; profile: none
- system prompt: runs/prompt-tests/prompts/p3-short.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| device | Vulkan0 | Vulkan0 | Vulkan0 (AMD Radeon RX 6750 XT) is the only available accelerator device. |
| n_gpu_layers | 99 | 99 | Meta-Llama-3.1-8B Q4_K_M (~4.9 GB) fits fully within the 12 GB VRAM of the RX 6750 XT, so offloading all layers provides maximum speed. |
| no_kv_offload | False | False | Offloading the KV cache to discrete GPU VRAM avoids PCIe memory bandwidth bottlenecks during generation. |
| no_op_offload | False | False | Disabling operator offloading forces execution back to host CPU, severely bottlenecking throughput. |
| vk_prefer_host_memory | False | False | The RX 6750 XT is a discrete GPU; allocating buffers in host system RAM across PCIe is significantly slower than using VRAM. |
| vk_disable_fusion | False | False | Disabling Vulkan kernel fusion prevents operator merging and increases GPU kernel execution overhead. |
| vk_disable_async | False | False | Disabling async compute queues prevents concurrent kernel execution on AMD RDNA2 architecture. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|

## Unchanged (full range): batch, cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, load_mode, no_host, poll, prio, repack, threads, ubatch, vk_disable_f16, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
