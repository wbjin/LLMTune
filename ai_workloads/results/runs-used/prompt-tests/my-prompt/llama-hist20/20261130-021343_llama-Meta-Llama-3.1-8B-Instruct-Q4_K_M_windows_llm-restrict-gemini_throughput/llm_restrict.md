# 20261130-021343_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-gemini_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: gemini, requested gemini-3.6-flash, answered by gemini-3.6-flash
- LLM wall time: 28.0 s; tokens: 15071 in, 1663 out (of which 1463 thinking); cost: $0.0000 (free tier)
- history: runs/20261121-035009_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-20iter-claude_throughput/warmup/trials.jsonl; profile: none
- system prompt: runs/prompt-tests/prompts/my-prompt-v2.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| device | Vulkan0 | Vulkan0 | Only Vulkan0 is available on this system. |
| no_kv_offload | False | False | Keeping KV cache offloaded to GPU VRAM avoids expensive host transfers and maintains high generation throughput. |
| vk_prefer_host_memory | False | False | The discrete AMD RX 6750 XT has 12GB dedicated VRAM; using host memory slows down tensor operations. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| n_gpu_layers | 0..99 | 32..99 | Llama 3.1 8B has 32 layers. Offloading fewer layers (e.g. 10 or 20) forces processing onto the CPU, dropping throughput from >65 t/s down to 3-4 t/s. |

## Unchanged (full range): batch, cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, load_mode, no_host, no_op_offload, poll, prio, repack, threads, ubatch, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
