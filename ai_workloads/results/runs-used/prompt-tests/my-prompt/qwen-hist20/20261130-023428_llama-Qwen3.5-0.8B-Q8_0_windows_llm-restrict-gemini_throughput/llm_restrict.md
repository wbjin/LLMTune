# 20261130-023428_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-gemini_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: gemini, requested gemini-3.6-flash, answered by gemini-3.6-flash
- LLM wall time: 9.0 s; tokens: 15483 in, 1865 out (of which 1613 thinking); cost: $0.0000 (free tier)
- history: runs/20261121-045310_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20iter-claude_throughput/warmup/trials.jsonl; profile: none
- system prompt: runs/prompt-tests/prompts/my-prompt.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| device | Vulkan0 | Vulkan0 | Only available GPU backend device on this system. |
| no_kv_offload | False | False | Keeping KV cache on host severely degrades token generation performance on discrete GPU. |
| no_op_offload | False | False | Disabling GPU operation offloading causes massive performance drops. |
| vk_prefer_host_memory | False | False | Preferring host memory degrades performance on discrete AMD RX 6750 XT GPU. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| n_gpu_layers | 0..99 | 32..99 | Model is tiny (0.8B); offloading fewer than 32 layers significantly reduces throughput. |
| batch | 32..4096 (pow2) | 512..4096 | Higher batch sizes avoid ubatch > batch constraint violations and improve prompt throughput. |
| ubatch | 32..2048 (pow2) | 256..2048 | Micro-batch sizes >= 256 provide significantly higher token generation performance. |

## Unchanged (full range): cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, load_mode, no_host, poll, prio, repack, threads, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
