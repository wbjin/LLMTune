# 20261130-023656_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-gemini_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: gemini, requested gemini-3.6-flash, answered by gemini-3.6-flash
- LLM wall time: 34.1 s; tokens: 15344 in, 1745 out (of which 1372 thinking); cost: $0.0000 (free tier)
- history: runs/20261121-045310_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20iter-claude_throughput/warmup/trials.jsonl; profile: none
- system prompt: runs/prompt-tests/prompts/p0-current.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| device | Vulkan0 | Vulkan0 | Vulkan0 is the only Vulkan compute device available on this host. |
| no_kv_offload | False | False | Offloading KV cache to host memory causes severe throughput regression (score drops from ~2.08 to <0.37). |
| no_op_offload | False | False | Disabling GPU operator offloading transfers computation to CPU and severely drops throughput. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| n_gpu_layers | 0..99 | 32..99 | The 0.8B model has fewer than 32 layers; keeping offload layers high ensures full GPU offload. |
| batch | 32..4096 (pow2) | 512..4096 | Higher logical batch size avoids evaluation failures due to the ubatch <= batch constraint. |
| flash_attn | auto, on, off | ['auto', 'on'] | Flash attention provides optimized attention processing for Vulkan backends. |

## Unchanged (full range): cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, load_mode, no_host, poll, prio, repack, threads, ubatch, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq, vk_prefer_host_memory
