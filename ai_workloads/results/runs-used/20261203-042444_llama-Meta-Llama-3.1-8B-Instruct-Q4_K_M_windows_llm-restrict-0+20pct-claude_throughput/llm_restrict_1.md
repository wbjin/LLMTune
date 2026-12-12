# 20261203-042444_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-0+20pct-claude_throughput (restrict call 1 of 2)

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 10.0 s (+0 s waiting on failed attempts, not counted); tokens: 7464 in, 1033 out (of which 411 thinking); cost: $0.0671 (API list price; billed to the Claude subscription)
- history: none (0 evaluations of this run); profile: none
- system prompt: <project>/LLMTune/ai_workloads/prompts/my-prompt.txt (exact text in request_1.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| n_gpu_layers | 99 | 99 | 8B Q4_K_M (~4.9GB) fits fully in 12GB VRAM; any partial offload drastically lowers tg throughput. |
| no_kv_offload | False | False | Keeping KV cache on host forces attention over PCIe/CPU each token; clearly harmful with ample VRAM. |
| vk_prefer_host_memory | False | False | Discrete GPU; placing buffers in host memory would make memory-bound token generation far slower. |
| device | Vulkan0 | Vulkan0 | Only available device. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|

## Unchanged (full range): batch, cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, load_mode, no_host, no_op_offload, poll, prio, repack, threads, ubatch, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
