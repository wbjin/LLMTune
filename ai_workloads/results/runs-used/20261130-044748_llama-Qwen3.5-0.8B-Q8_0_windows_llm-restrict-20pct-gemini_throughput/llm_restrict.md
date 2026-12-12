# 20261130-044748_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20pct-gemini_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: gemini, requested gemini-3.6-flash, answered by gemini-3.6-flash
- LLM wall time: 45.3 s; tokens: 18836 in, 1752 out (of which 1350 thinking); cost: $0.0000 (free tier)
- history: <project>/LLMTune/ai_workloads/runs/20261130-044748_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20pct-gemini_throughput/warmup/trials.jsonl; profile: none
- system prompt: runs/prompt-tests/prompts/p2-disasters.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| device | Vulkan0 | Vulkan0 | Vulkan0 is the only available device on this platform. |
| no_kv_offload | False | False | Offloading KV cache to CPU reduces throughput to less than 35% of baseline. |
| vk_prefer_host_memory | False | False | Preferring host memory in Vulkan drops throughput drastically to ~15% of baseline. |
| no_op_offload | False | False | Disabling GPU operation offloading severely degrades inference performance. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| n_gpu_layers | 0..99 | 32..99 | Offloading fewer layers to GPU causes CPU bottlenecking, severe performance degradation. |
| batch | 32..4096 (pow2) | 256..4096 | Avoid very small batch sizes that cause constraint violations or underutilize the GPU. |
| ubatch | 32..2048 (pow2) | 128..2048 | Very small micro-batch sizes increase overhead and risk ubatch > batch constraint violations. |

## Unchanged (full range): cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, load_mode, no_host, poll, prio, repack, threads, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
