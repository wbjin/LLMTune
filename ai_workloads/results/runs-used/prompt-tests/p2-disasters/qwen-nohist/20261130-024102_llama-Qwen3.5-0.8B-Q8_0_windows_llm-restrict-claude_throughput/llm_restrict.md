# 20261130-024102_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 14.9 s; tokens: 7096 in, 1294 out (of which 766 thinking); cost: $0.0722 (API list price; billed to the Claude subscription)
- history: none; profile: none
- system prompt: runs/prompt-tests/prompts/p2-disasters.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| n_gpu_layers | 99 | 99 | 0.8B model fits easily in 12 GB of VRAM. Running any layers on the CPU would cut token-generation speed a lot, and every value at or above the layer count behaves the same. |
| no_kv_offload | False | False | Keeping the KV cache on the host makes attention run on the CPU or go over PCIe every token, which would sharply reduce speed on this discrete GPU. |
| vk_prefer_host_memory | False | False | This is a discrete GPU, so weights in host memory would be read over PCIe and token generation would slow heavily. This option is only useful on integrated GPUs that share system memory. |
| repack | True | True | Only affects weights on the CPU. With full GPU offload it makes no difference, so pinning it keeps the search smaller. |
| cpu_tiled_mm | False | False | Only affects CPU matrix multiplies, which don't run when every layer is on the GPU. |
| cpu_disable_fusion | False | False | Only affects CPU operator fusion, which doesn't apply when every layer is on the GPU. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|

## Unchanged (full range): batch, cpu_mask, cpu_strict, device, flash_attn, load_mode, no_host, no_op_offload, poll, prio, threads, ubatch, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
