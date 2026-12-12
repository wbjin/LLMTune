# 20261130-023808_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 14.2 s; tokens: 7154 in, 1226 out (of which 801 thinking); cost: $0.0709 (API list price; billed to the Claude subscription)
- history: none; profile: none
- system prompt: runs/prompt-tests/prompts/p1-evidence.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| device | Vulkan0 | Vulkan0 | Only one device is available (Vulkan0, RX 6750 XT), so this is the only value in the domain. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| batch | 32..4096 (pow2) | 32..1024 | For causal models llama.cpp caps n_batch at n_ctx. Here n_ctx is n_prompt+n_gen = 640 (768 after padding), so 1024, 2048 and 4096 all run the same effective batch. 1024 stands in for all of them. |
| ubatch | 32..2048 (pow2) | 32..1024 | ubatch is capped at the effective n_batch (at most 768 here), so 2048 behaves the same as 1024. |
| n_gpu_layers | 0..99 | 0..48 | A 0.8B model has far fewer than 48 layers (about 24-28), so any value of 48 or more already means all layers are offloaded, the same as 99. |

## Unchanged (full range): cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, load_mode, no_host, no_kv_offload, no_op_offload, poll, prio, repack, threads, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq, vk_prefer_host_memory
