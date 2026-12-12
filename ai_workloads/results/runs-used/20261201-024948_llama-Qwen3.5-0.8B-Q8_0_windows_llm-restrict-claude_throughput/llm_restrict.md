# 20261201-024948_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 14.6 s (+0 s waiting on failed attempts, not counted); tokens: 7456 in, 1303 out (of which 434 thinking); cost: $0.0857 (API list price; billed to the Claude subscription)
- history: none (0 evaluations of this run); profile: none
- system prompt: <project>/LLMTune/ai_workloads/prompts/my-prompt.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| n_gpu_layers | 99 | 99 | Tiny 0.8B Q8 model fits easily in 12GB VRAM; any CPU-resident layers severely hurt tg throughput. |
| no_kv_offload | False | False | Host-resident KV cache forces PCIe traffic every token on a discrete GPU; clearly slower. |
| vk_prefer_host_memory | False | False | Only useful for UMA iGPUs; on discrete RX 6750 XT it puts buffers in slow host memory. |
| device | Vulkan0 | Vulkan0 | Only available device. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|

## Unchanged (full range): batch, cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, load_mode, no_host, no_op_offload, poll, prio, repack, threads, ubatch, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
