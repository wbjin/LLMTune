# 20261202-194929_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-0pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 10.1 s (+0 s waiting on failed attempts, not counted); tokens: 7463 in, 1049 out (of which 511 thinking); cost: $0.0807 (API list price; billed to the Claude subscription)
- history: none (0 evaluations of this run); profile: none
- system prompt: <project>/LLMTune/ai_workloads/prompts/my-prompt.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| n_gpu_layers | 99 | 99 | The 8B Q4_K_M model (~4.9 GB) fits entirely in the 12 GB of VRAM. Offloading only some layers would sharply reduce token-generation speed. |
| device | Vulkan0 | Vulkan0 | It is the only device available. |
| no_kv_offload | False | False | Keeping the KV cache in host memory on a discrete GPU adds PCIe transfers to every generated token, which hurts token-generation speed. |
| vk_prefer_host_memory | False | False | This is a discrete GPU, not a shared-memory integrated GPU. Putting buffers in host memory would make generation limited by PCIe bandwidth. |
| vk_disable_f16 | False | False | RDNA2 supports fp16 natively. Disabling it forces slower fp32 code paths without any benefit. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|

## Unchanged (full range): batch, cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, load_mode, no_host, no_op_offload, poll, prio, repack, threads, ubatch, vk_disable_async, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
