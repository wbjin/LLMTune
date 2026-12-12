# 20261130-023323_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-gemini_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: gemini, requested gemini-3.6-flash, answered by gemini-3.6-flash
- LLM wall time: 8.1 s; tokens: 4802 in, 1783 out (of which 1462 thinking); cost: $0.0000 (free tier)
- history: none; profile: none
- system prompt: runs/prompt-tests/prompts/my-prompt.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| device | Vulkan0 | Vulkan0 | Vulkan0 is the only available hardware execution target on this system. |
| no_kv_offload | False | False | Storing the KV cache on host memory severely impacts throughput due to PCIe transfer overhead on discrete GPUs. |
| vk_prefer_host_memory | False | False | Preferring host memory degrades performance on discrete GPUs with dedicated VRAM like the RX 6750 XT. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| n_gpu_layers | 0..99 | 24..99 | The 0.8B model fits completely in GPU VRAM; restricting to full or near-full offload prevents slow CPU layer fallback. |
| threads | 1..32 | 2..16 | Limits CPU worker threads to physical core counts to avoid context switching and SMT contention during Vulkan dispatch. |

## Unchanged (full range): batch, cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, load_mode, no_host, no_op_offload, poll, prio, repack, ubatch, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
