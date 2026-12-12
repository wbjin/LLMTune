# 20261130-024321_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-gemini_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: gemini, requested gemini-3.6-flash, answered by gemini-3.6-flash
- LLM wall time: 11.1 s; tokens: 4508 in, 2302 out (of which 1771 thinking); cost: $0.0000 (free tier)
- history: none; profile: none
- system prompt: runs/prompt-tests/prompts/p3-short.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| device | Vulkan0 | Vulkan0 | Vulkan0 is the only available GPU backend device on this system. |
| n_gpu_layers | 99 | 99 | The 0.8B model easily fits entirely in 12GB dGPU VRAM, so offloading all layers yields maximum throughput. |
| no_kv_offload | False | False | Keeping the KV cache in VRAM avoids PCIe transfer bottlenecks during generation. |
| no_op_offload | False | False | Disabling GPU op offloading would unnecessarily execute tensor operations on the slower CPU. |
| vk_prefer_host_memory | False | False | Dedicated dGPU VRAM is significantly faster than system host memory over PCIe. |
| vk_disable_f16 | False | False | Disabling FP16 hardware acceleration degrades GPU execution throughput. |
| vk_disable_fusion | False | False | Kernel fusion reduces dispatch overhead and memory bandwidth requirements on Vulkan. |
| vk_disable_graph_optimize | False | False | Graph optimization is essential for minimal kernel execution latencies on GPU. |
| vk_disable_async | False | False | Disabling async compute queues degrades overall GPU utilization. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| batch | 32..4096 (pow2) | 512..4096 | Logical batch size below prompt length (512) forces unnecessary batch splitting. |

## Unchanged (full range): cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, load_mode, no_host, poll, prio, repack, threads, ubatch, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
