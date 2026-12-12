# 20261130-023731_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-gemini_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: gemini, requested gemini-3.6-flash, answered by gemini-3.6-flash
- LLM wall time: 23.9 s; tokens: 15344 in, 1920 out (of which 1524 thinking); cost: $0.0000 (free tier)
- history: runs/20261121-045310_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20iter-claude_throughput/warmup/trials.jsonl; profile: none
- system prompt: runs/prompt-tests/prompts/p0-current.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| device | Vulkan0 | Vulkan0 | Vulkan0 is the only GPU device available on this host. |
| no_kv_offload | False | False | Keeping KV cache on CPU host causes severe throughput regressions when offloading execution to Vulkan GPU. |
| no_op_offload | False | False | Disabling offload of host-resident tensor operations to GPU degrades overall execution speed. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| n_gpu_layers | 0..99 | 24..99 | Qwen3.5-0.8B has fewer than 30 layers; setting n_gpu_layers >= 24 guarantees full GPU offload, avoiding slow CPU layer fallbacks. |
| batch | 32..4096 (pow2) | 512..4096 | Very small logical batch sizes cause constraint violations with micro-batching and underutilize GPU throughput. |
| ubatch | 32..2048 (pow2) | 256..2048 | Physical batch sizes of 512-1024 show best prompt processing and token generation performance on this GPU workload. |

## Unchanged (full range): cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, load_mode, no_host, poll, prio, repack, threads, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq, vk_prefer_host_memory
