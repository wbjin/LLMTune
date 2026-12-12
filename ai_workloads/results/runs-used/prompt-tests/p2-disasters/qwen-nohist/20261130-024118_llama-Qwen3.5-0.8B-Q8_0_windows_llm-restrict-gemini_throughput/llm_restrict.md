# 20261130-024118_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-gemini_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: gemini, requested gemini-3.6-flash, answered by gemini-3.6-flash
- LLM wall time: 12.0 s; tokens: 4574 in, 2263 out (of which 1539 thinking); cost: $0.0000 (free tier)
- history: none; profile: none
- system prompt: runs/prompt-tests/prompts/p2-disasters.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| device | Vulkan0 | Vulkan0 | Vulkan0 is the only available acceleration device on this system. |
| n_gpu_layers | 99 | 99 | The 0.8B model easily fits entirely in the 12GB VRAM of the RX 6750 XT; keeping all layers offloaded avoids severe PCIe transfer bottlenecks. |
| vk_prefer_host_memory | False | False | Forcing host memory over PCIe on a discrete GPU severely throttles memory bandwidth compared to native VRAM. |
| no_kv_offload | False | False | Keeping the KV cache in VRAM is crucial for maintaining maximum token generation throughput. |
| vk_disable_f16 | False | False | Disabling FP16 hardware acceleration on RDNA2 architecture degrades compute performance significantly. |
| vk_disable_fusion | False | False | Disabling Vulkan kernel fusion increases dispatch overhead for small models. |
| vk_disable_graph_optimize | False | False | Graph optimizations are vital for reducing execution latency during token generation. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| threads | 1..32 | 1..16 | The host CPU has 16 physical cores; exceeding 16 threads introduces SMT thread contention with negligible benefit when offloaded to GPU. |
| batch | 32..4096 (pow2) | 128..4096 | Given n_prompt=512, very small batch sizes reduce batching efficiency without performance benefit. |
| ubatch | 32..2048 (pow2) | 64..2048 | Extremely small physical batch sizes increase dispatch count unnecessarily for prompt evaluation. |
| flash_attn | auto, on, off | ['auto', 'on'] | Explicitly turning flash attention off needlessly degrades prompt processing efficiency. |
| load_mode | auto, none, mmap, mlock, mmap+mlock, dio | ['auto', 'mmap', 'mlock', 'mmap+mlock'] | Excludes 'none' and 'dio' modes which are unsuitable or unoptimized for this benchmark setup. |

## Unchanged (full range): cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, no_host, no_op_offload, poll, prio, repack, vk_disable_async, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
