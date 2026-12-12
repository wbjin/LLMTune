# 20261130-023210_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 11.7 s; tokens: 7455 in, 969 out (of which 541 thinking); cost: $0.0658 (API list price; billed to the Claude subscription)
- history: none; profile: none
- system prompt: runs/prompt-tests/prompts/my-prompt.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| n_gpu_layers | 99 | 99 | A 0.8B Q8 model fits easily in the 12 GB RX 6750 XT. Keeping any layers on the CPU would cut token-generation speed a lot. |
| no_kv_offload | False | False | Keeping the KV cache in host memory on a discrete GPU adds a PCIe trip for every token and slows generation badly. |
| vk_prefer_host_memory | False | False | This only helps integrated GPUs that share system memory. On a discrete card, buffers in host memory make bandwidth much worse. |
| device | Vulkan0 | Vulkan0 | It is the only device available. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| load_mode | auto, none, mmap, mlock, mmap+mlock, dio | ['auto', 'none', 'mmap', 'dio'] | The mlock modes may fail because of memory-lock limits, and they don't help a model that is fully offloaded to the GPU. |

## Unchanged (full range): batch, cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, no_host, no_op_offload, poll, prio, repack, threads, ubatch, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
