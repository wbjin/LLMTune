# 20261130-023453_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 12.1 s; tokens: 7215 in, 955 out (of which 437 thinking); cost: $0.0654 (API list price; billed to the Claude subscription)
- history: none; profile: none
- system prompt: runs/prompt-tests/prompts/p0-current.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| device | Vulkan0 | Vulkan0 | Only one allowed value (single RX 6750 XT); pinning removes nothing. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|

## Unchanged (full range): batch, cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, load_mode, n_gpu_layers, no_host, no_kv_offload, no_op_offload, poll, prio, repack, threads, ubatch, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq, vk_prefer_host_memory
