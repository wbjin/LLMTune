# 20261121-162201_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 23.9 s; tokens: 7224 in, 1977 out (of which 1015 thinking); cost: $0.0973 (API list price; billed to the Claude subscription)
- history: none; profile: none
- system prompt: runs/prompt-tests/prompts/p0-current.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| device | Vulkan0 | Vulkan0 | Only available value. |
| n_gpu_layers | 99 | 99 | Model (32 layers + output) fits fully in 12 GB VRAM; values 33-99 are identical and partial offload moves weight streaming to much slower DDR4, strictly hurting tg. |
| vk_prefer_host_memory | False | False | Discrete GPU: placing weights in host memory forces PCIe reads per token, drastically lowering tg; only useful on UMA iGPUs. |
| vk_force_mmvq | False | False | Keeps the default; avoids the forbidden combination with vk_disable_mmvq while vk_disable_mmvq stays searchable. Forcing MMVQ is a slowdown on AMD (default heuristic already picks the best path). |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|

## Unchanged (full range): batch, cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, load_mode, no_host, no_kv_offload, no_op_offload, poll, prio, repack, threads, ubatch, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq
