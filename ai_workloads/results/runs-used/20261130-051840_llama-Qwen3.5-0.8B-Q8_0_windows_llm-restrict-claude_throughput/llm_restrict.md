# 20261130-051840_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 15.4 s; tokens: 7457 in, 1385 out (of which 472 thinking); cost: $0.0873 (API list price; billed to the Claude subscription)
- history: none; profile: none
- system prompt: runs/prompt-tests/prompts/my-prompt.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| n_gpu_layers | 99 | 99 | Tiny 0.8B Q8 model fits easily in 12GB VRAM; any CPU-resident layers would severely hurt bandwidth-bound token generation. |
| no_kv_offload | False | False | Keeping KV cache on host forces PCIe traffic per token on a discrete GPU; clearly harmful. |
| vk_prefer_host_memory | False | False | Discrete GPU (RX 6750 XT); host-memory buffers would drastically cut bandwidth. Only useful on UMA iGPUs. |
| device | Vulkan0 | Vulkan0 | Only available device. |
| repack | True | True | Only affects CPU-resident weights; with full offload it is irrelevant, keep default to avoid wasted evaluations. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|

## Unchanged (full range): batch, cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, load_mode, no_host, no_op_offload, poll, prio, threads, ubatch, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
