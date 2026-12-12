# 20261121-162553_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-gemini_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: gemini, requested gemini-3.6-flash, answered by gemini-3.6-flash
- LLM wall time: 20.4 s; tokens: 15292 in, 3541 out (of which 3272 thinking); cost: $0.0000 (free tier)
- history: runs/20261121-045310_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20iter-claude_throughput/warmup/trials.jsonl; profile: none
- system prompt: runs/prompt-tests/prompts/p1-evidence.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| device | Vulkan0 | Vulkan0 | Only Vulkan0 device is available on this platform. |
| no_kv_offload | False | False | Disabling GPU KV offload degrades throughput to under 0.37x vs over 2.08x when enabled. |
| no_op_offload | False | False | Disabling tensor op offloading to GPU drops throughput to below 0.36x baseline. |
| vk_prefer_host_memory | False | False | Using host memory instead of discrete VRAM drops performance to <0.15x. |
| vk_disable_f16 | False | False | Disabling FP16 Vulkan shaders severely hurts performance on RX 6750 XT (scores <0.36). |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| n_gpu_layers | 0..99 | 80..99 | Low layer offload (5, 51) resulted in scores <= 0.22, whereas high offload (87-99) achieved top scores up to 2.088. |

## Unchanged (full range): batch, cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, load_mode, no_host, poll, prio, repack, threads, ubatch, vk_disable_async, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
