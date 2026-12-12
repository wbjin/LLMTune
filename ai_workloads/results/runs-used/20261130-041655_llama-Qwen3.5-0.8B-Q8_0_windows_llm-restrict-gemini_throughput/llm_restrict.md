# 20261130-041655_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-gemini_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: gemini, requested gemini-3.6-flash, answered by gemini-3.6-flash
- LLM wall time: 58.1 s; tokens: 4573 in, 2118 out (of which 1600 thinking); cost: $0.0000 (free tier)
- history: none; profile: none
- system prompt: runs/prompt-tests/prompts/p2-disasters.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| device | Vulkan0 | Vulkan0 | Only one Vulkan GPU device is available on this system. |
| n_gpu_layers | 99 | 99 | The 0.8B model fits entirely in GPU VRAM; CPU offloading degrades throughput severely. |
| vk_prefer_host_memory | False | False | Using host system RAM instead of discrete VRAM drastically reduces memory bandwidth. |
| no_kv_offload | False | False | Keeping KV cache off GPU severely slows down token generation throughput. |
| vk_disable_f16 | False | False | Disabling fp16 compute degrades performance on Vulkan with RDNA2 GPUs. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| threads | 1..32 | 1..16 | CPU workload is lightweight for GPU offloading; 16 physical cores suffice and avoid SMT thread contention. |
| batch | 32..4096 (pow2) | 128..4096 | Extremely small batch sizes (<128) introduce heavy overhead and drop throughput. |
| ubatch | 32..2048 (pow2) | 128..2048 | Micro-batch sizes below 128 severely reduce compute throughput during prompt processing. |
| load_mode | auto, none, mmap, mlock, mmap+mlock, dio | ['auto', 'mmap', 'none'] | Direct I/O and mlock modes frequently fail or underperform under WSL2 / Windows permissions. |

## Unchanged (full range): cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, no_host, no_op_offload, poll, prio, repack, vk_disable_async, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
