# 20261203-011554_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-0pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 10.1 s (+0 s waiting on failed attempts, not counted); tokens: 7463 in, 1041 out (of which 455 thinking); cost: $0.0805 (API list price; billed to the Claude subscription)
- history: none (0 evaluations of this run); profile: none
- system prompt: <project>/LLMTune/ai_workloads/prompts/my-prompt.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| n_gpu_layers | 99 | 99 | The 8B Q4_K_M model (~4.9 GB) fits entirely in 12 GB of VRAM. Partial offload makes token generation much slower and risks the 65 s timeout. |
| device | Vulkan0 | Vulkan0 | Only one value is available. |
| no_kv_offload | False | False | Keeping the KV cache in host memory forces attention to run over PCIe or on the CPU, which seriously slows token generation on a discrete GPU. |
| vk_prefer_host_memory | False | False | This option only helps integrated GPUs that share system memory. On a discrete GPU it would put weights in host memory and cut bandwidth by about 10x. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|

## Unchanged (full range): batch, cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, load_mode, no_host, no_op_offload, poll, prio, repack, threads, ubatch, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
