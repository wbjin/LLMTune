# 20261121-162905_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-gemini_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: gemini, requested gemini-3.6-flash, answered by gemini-3.6-flash
- LLM wall time: 9.1 s; tokens: 15189 in, 1592 out (of which 1071 thinking); cost: $0.0000 (free tier)
- history: runs/20261121-045310_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20iter-claude_throughput/warmup/trials.jsonl; profile: none
- system prompt: runs/prompt-tests/prompts/p3-short.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| device | Vulkan0 | Vulkan0 | Vulkan0 is the only GPU device available on this host system. |
| no_kv_offload | False | False | Disabling GPU offload for KV cache severely reduces throughput from ~204 tg_tps to ~35 tg_tps. |
| no_op_offload | False | False | Disabling offloading of host-resident tensor ops to the GPU causes severe throughput degradation. |
| vk_disable_f16 | False | False | Disabling FP16 execution in Vulkan backend drops performance dramatically. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| n_gpu_layers | 0..99 | 60..99 | Offloading at least 60 layers (up to 99 / all) is required to achieve high token generation throughput. |
| batch | 32..4096 (pow2) | 1024..4096 | Higher logical batch sizes (>= 1024) consistently produce the top-performing configurations. |
| ubatch | 32..2048 (pow2) | 256..2048 | Micro-batch sizes below 256 cause high overhead; top results use ubatch between 512 and 1024. |
| load_mode | auto, none, mmap, mlock, mmap+mlock, dio | ['auto', 'mmap', 'mmap+mlock'] | Memory-mapped loading modes perform reliably while modes like 'none' degrade loading and runtime efficiency. |

## Unchanged (full range): cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, no_host, poll, prio, repack, threads, vk_disable_async, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq, vk_prefer_host_memory
