# 20261130-021437_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-gemini_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: gemini, requested gemini-3.6-flash, answered by gemini-3.6-flash
- LLM wall time: 23.6 s; tokens: 15483 in, 2302 out (of which 2017 thinking); cost: $0.0000 (free tier)
- history: runs/20261121-045310_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20iter-claude_throughput/warmup/trials.jsonl; profile: none
- system prompt: runs/prompt-tests/prompts/my-prompt-v2.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| no_kv_offload | False | False | Keeping KV cache on host memory severely reduces token generation throughput on a discrete GPU. |
| no_op_offload | False | False | Disabling GPU op offloading forces execution onto CPU, degrading overall inference performance. |
| device | Vulkan0 | Vulkan0 | Vulkan0 is the only available GPU device on this host. |
| vk_prefer_host_memory | False | False | Preferring host memory over VRAM on a discrete GPU severely bottlenecks memory bandwidth. |
| vk_disable_f16 | False | False | Disabling FP16 math forces slower execution paths on Vulkan hardware. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| n_gpu_layers | 0..99 | 80..99 | Offloading all or nearly all model layers to the dedicated GPU yields maximum throughput. |
| batch | 32..4096 (pow2) | 512..4096 | Sufficiently large batch sizes avoid ubatch constraint failures and optimize compute. |
| ubatch | 32..2048 (pow2) | 256..2048 | Higher micro-batch sizes significantly improve prompt processing and batch efficiency. |

## Unchanged (full range): cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, load_mode, no_host, poll, prio, repack, threads, vk_disable_async, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
