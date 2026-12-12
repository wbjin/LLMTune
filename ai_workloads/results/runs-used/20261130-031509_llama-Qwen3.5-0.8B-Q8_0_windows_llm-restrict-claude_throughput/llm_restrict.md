# 20261130-031509_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 12.7 s; tokens: 7095 in, 1011 out (of which 603 thinking); cost: $0.0665 (API list price; billed to the Claude subscription)
- history: none; profile: none
- system prompt: runs/prompt-tests/prompts/p2-disasters.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| no_kv_offload | False | False | With KV cache on the host on a discrete GPU, attention runs on the CPU or goes over PCIe every layer, which would likely make generation far slower than baseline. |
| vk_prefer_host_memory | False | False | On a discrete RX 6750 XT, keeping weights and buffers in host memory makes the GPU read them over PCIe, which would likely make generation far slower. |
| device | Vulkan0 | Vulkan0 | This is the only device available. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| n_gpu_layers | 0..99 | 24..99 | The model is tiny (0.8B) and fits easily in 12 GB of VRAM. Putting many layers on the CPU adds sync and transfer overhead per token and would likely cut generation speed below half. This range keeps full offload and near-full offload. |

## Unchanged (full range): batch, cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, load_mode, no_host, no_op_offload, poll, prio, repack, threads, ubatch, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
