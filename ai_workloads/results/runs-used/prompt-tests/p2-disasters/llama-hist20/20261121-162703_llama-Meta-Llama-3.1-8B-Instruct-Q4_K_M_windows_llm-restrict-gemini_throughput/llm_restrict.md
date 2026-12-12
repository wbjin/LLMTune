# 20261121-162703_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-gemini_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: gemini, requested gemini-3.6-flash, answered by gemini-3.6-flash
- LLM wall time: 21.2 s; tokens: 14843 in, 1660 out (of which 1306 thinking); cost: $0.0000 (free tier)
- history: runs/20261121-035009_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-20iter-claude_throughput/warmup/trials.jsonl; profile: none
- system prompt: runs/prompt-tests/prompts/p2-disasters.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| device | Vulkan0 | Vulkan0 | Only Vulkan0 device (AMD Radeon RX 6750 XT) is available on this system. |
| no_kv_offload | False | False | Offloading KV cache to host RAM on a discrete GPU causes >90% throughput drop. |
| no_op_offload | False | False | Disabling op offload to GPU forces execution onto CPU, severely degrading performance. |
| vk_prefer_host_memory | False | False | Discrete RX 6750 XT GPU performance degrades drastically when preferring host memory. |
| vk_disable_f16 | False | False | Disabling FP16 hardware acceleration on Vulkan causes severe performance loss. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| n_gpu_layers | 0..99 | 32..99 | Full or near-full GPU layer offload is required to maintain acceptable inference speed on discrete GPU. |

## Unchanged (full range): batch, cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, load_mode, no_host, poll, prio, repack, threads, ubatch, vk_disable_async, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
