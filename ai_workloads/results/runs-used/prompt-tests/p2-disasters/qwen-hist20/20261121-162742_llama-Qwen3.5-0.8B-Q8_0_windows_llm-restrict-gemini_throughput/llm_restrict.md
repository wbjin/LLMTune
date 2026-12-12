# 20261121-162742_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-gemini_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: gemini, requested gemini-3.6-flash, answered by gemini-3.6-flash
- LLM wall time: 8.8 s; tokens: 15255 in, 1785 out (of which 1373 thinking); cost: $0.0000 (free tier)
- history: runs/20261121-045310_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20iter-claude_throughput/warmup/trials.jsonl; profile: none
- system prompt: runs/prompt-tests/prompts/p2-disasters.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| device | Vulkan0 | Vulkan0 | Only GPU device available on this host. |
| no_kv_offload | False | False | Keeping KV cache on host causes severe throughput degradation (scores drop below 0.37). |
| no_op_offload | False | False | Disabling GPU operation offload forces CPU execution and severely drops performance. |
| vk_prefer_host_memory | False | False | Preferring host memory over VRAM on a discrete Vulkan GPU degrades performance by up to 10x. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| n_gpu_layers | 0..99 | 70..99 | Offloading all model layers to the discrete GPU is required to maximize token generation throughput. |
| batch | 32..4096 (pow2) | 512..4096 | Logical batch size must be sufficiently large and greater than or equal to ubatch. |
| ubatch | 32..2048 (pow2) | 256..2048 | Micro-batch sizes of 512-1024 showed the highest performance scaling. |

## Unchanged (full range): cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, load_mode, no_host, poll, prio, repack, threads, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
