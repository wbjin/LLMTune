# 20261130-134458_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20pct-gemini_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: gemini, requested gemini-3.6-flash, answered by gemini-3.6-flash
- LLM wall time: 39.9 s (+0 s waiting on failed attempts, not counted); tokens: 12720 in, 2231 out (of which 1992 thinking); cost: $0.0000 (free tier)
- history: <project>/LLMTune/ai_workloads/runs/20261130-134458_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20pct-gemini_throughput/warmup/trials.jsonl; profile: none
- system prompt: runs/prompt-tests/prompts/p0-current.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| device | Vulkan0 | Vulkan0 | Vulkan0 is the only available device on this system. |
| vk_prefer_host_memory | False | False | Preferring host memory on a discrete GPU severely bottlenecks VRAM bandwidth and drops token generation throughput by ~85%. |
| vk_disable_f16 | False | False | Disabling float16 math forces slower precision pathways, resulting in severe token generation performance degradation. |
| no_kv_offload | False | False | Keeping the KV cache in system RAM instead of GPU VRAM severely limits memory bandwidth during generation. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|

## Unchanged (full range): batch, cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, load_mode, n_gpu_layers, no_host, no_op_offload, poll, prio, repack, threads, ubatch, vk_disable_async, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
