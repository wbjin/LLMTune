# 20261121-162356_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-gemini_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: gemini, requested gemini-3.6-flash, answered by gemini-3.6-flash
- LLM wall time: 26.9 s; tokens: 15344 in, 1695 out (of which 1502 thinking); cost: $0.0000 (free tier)
- history: runs/20261121-045310_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20iter-claude_throughput/warmup/trials.jsonl; profile: none
- system prompt: runs/prompt-tests/prompts/p0-current.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| device | Vulkan0 | Vulkan0 | Vulkan0 is the only available GPU execution target on this platform. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| batch | 32..4096 (pow2) | 256..4096 | Very small logical batch sizes cause frequent constraint violations with ubatch and reduce throughput. |
| ubatch | 32..2048 (pow2) | 128..2048 | Higher micro-batch sizes improve prompt processing and overall execution pipeline performance. |

## Unchanged (full range): cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, load_mode, n_gpu_layers, no_host, no_kv_offload, no_op_offload, poll, prio, repack, threads, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq, vk_prefer_host_memory
