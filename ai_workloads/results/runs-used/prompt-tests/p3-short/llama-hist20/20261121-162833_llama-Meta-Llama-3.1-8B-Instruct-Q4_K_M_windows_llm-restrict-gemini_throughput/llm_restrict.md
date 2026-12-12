# 20261121-162833_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-gemini_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: gemini, requested gemini-3.6-flash, answered by gemini-3.6-flash
- LLM wall time: 13.5 s; tokens: 14777 in, 2748 out (of which 2516 thinking); cost: $0.0000 (free tier)
- history: runs/20261121-035009_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-20iter-claude_throughput/warmup/trials.jsonl; profile: none
- system prompt: runs/prompt-tests/prompts/p3-short.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| device | Vulkan0 | Vulkan0 | Only available GPU device on this system. |
| no_kv_offload | False | False | Keeping KV cache in host memory drastically reduces token generation speed on dedicated GPU. |
| no_op_offload | False | False | Disabling GPU operation offload forces CPU execution, causing severe performance drops. |
| vk_prefer_host_memory | False | False | Using host memory instead of VRAM severely limits memory bandwidth on discrete RX 6750 XT. |
| vk_disable_f16 | False | False | Disabling FP16 hardware acceleration on Vulkan leads to significant compute slowdowns. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| n_gpu_layers | 0..99 | 32..99 | Llama 3.1 8B has 32 layers; offloading fewer than 32 layers leaves model layers on CPU causing slow PCIe transfer bottlenecks. |

## Unchanged (full range): batch, cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, load_mode, no_host, poll, prio, repack, threads, ubatch, vk_disable_async, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
