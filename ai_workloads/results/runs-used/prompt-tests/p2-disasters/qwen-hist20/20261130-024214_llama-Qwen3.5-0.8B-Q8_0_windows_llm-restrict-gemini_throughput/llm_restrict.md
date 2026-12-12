# 20261130-024214_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-gemini_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: gemini, requested gemini-3.6-flash, answered by gemini-3.6-flash
- LLM wall time: 13.9 s; tokens: 15255 in, 2693 out (of which 2172 thinking); cost: $0.0000 (free tier)
- history: runs/20261121-045310_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20iter-claude_throughput/warmup/trials.jsonl; profile: none
- system prompt: runs/prompt-tests/prompts/p2-disasters.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| device | Vulkan0 | Vulkan0 | Only one GPU device available on this platform. |
| no_kv_offload | False | False | Keeping KV cache off GPU severely drops throughput (scores < 0.37 vs > 1.8). |
| no_op_offload | False | False | Disabling op offloading to GPU causes severe performance degradation. |
| vk_prefer_host_memory | False | False | Preferring host memory degrades Vulkan backend performance on discrete GPU. |
| vk_disable_f16 | False | False | Disabling FP16 math operations severely slows down Vulkan compute execution. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| n_gpu_layers | 0..99 | 80..99 | Full GPU layer offload is required for optimal inference throughput on this 0.8B model. |
| batch | 32..4096 (pow2) | 512..4096 | Small logical batch sizes restrict prompt processing throughput and risk breaking ubatch <= batch constraint. |
| ubatch | 32..2048 (pow2) | 256..2048 | Higher micro-batch sizes (512-1024) consistently produce top throughput scores (>1.8x baseline). |
| threads | 1..32 | 8..32 | Using fewer than 8 CPU threads degrades compute performance for host-side workload elements. |

## Unchanged (full range): cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, load_mode, no_host, poll, prio, repack, vk_disable_async, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
