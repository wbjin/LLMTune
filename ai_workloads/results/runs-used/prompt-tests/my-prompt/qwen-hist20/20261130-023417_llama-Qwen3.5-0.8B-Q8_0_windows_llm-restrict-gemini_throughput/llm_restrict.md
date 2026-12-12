# 20261130-023417_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-gemini_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: gemini, requested gemini-3.6-flash, answered by gemini-3.6-flash
- LLM wall time: 9.9 s; tokens: 15483 in, 1824 out (of which 1364 thinking); cost: $0.0000 (free tier)
- history: runs/20261121-045310_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20iter-claude_throughput/warmup/trials.jsonl; profile: none
- system prompt: runs/prompt-tests/prompts/my-prompt.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| device | Vulkan0 | Vulkan0 | Vulkan0 is the only available discrete GPU device. |
| no_kv_offload | False | False | Keeping KV cache off GPU severely drops throughput on Vulkan. |
| no_op_offload | False | False | Disabling operation offloading fallback forces operations onto CPU, causing severe bottleneck. |
| vk_prefer_host_memory | False | False | The RX 6750 XT is a discrete GPU; allocating host RAM instead of VRAM severely lowers memory bandwidth. |
| vk_disable_f16 | False | False | Disabling FP16 hardware acceleration on GPU severely degrades inference speed. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| n_gpu_layers | 0..99 | 80..99 | The 0.8B model fits completely in VRAM; offloading fewer layers severely hurts throughput. |
| ubatch | 32..2048 (pow2) | 256..2048 | Higher micro-batch sizes deliver significantly better prompt and token generation performance. |
| batch | 32..4096 (pow2) | 512..4096 | Batch size must remain larger than or equal to ubatch to satisfy constraints and maintain throughput. |

## Unchanged (full range): cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, load_mode, no_host, poll, prio, repack, threads, vk_disable_async, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
