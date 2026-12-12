# 20261130-024229_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 16.3 s; tokens: 7005 in, 1514 out (of which 874 thinking); cost: $0.0779 (API list price; billed to the Claude subscription)
- history: none; profile: none
- system prompt: runs/prompt-tests/prompts/p3-short.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| n_gpu_layers | 99 | 99 | 0.8B Q8_0 model fits easily in 12 GB VRAM. Offloading every layer to the RX 6750 XT always gives faster token generation than a partial CPU split. |
| device | Vulkan0 | Vulkan0 | This is the only option. |
| no_kv_offload | False | False | Keeping the KV cache on the host makes every token's attention go over PCIe, which only slows generation on a discrete GPU. |
| vk_prefer_host_memory | False | False | This only helps on UMA iGPUs. On a discrete GPU, putting buffers in host memory cuts bandwidth for weight reads. |
| batch | 2048 | 2048 | Only affects prompt processing, and the score is tg_tps only. Pinning it removes a dimension that doesn't matter. |
| ubatch | 512 | 512 | Only affects prompt processing, and the score is tg_tps only. Keeping 512 satisfies ubatch <= batch. |
| repack | True | True | Only affects weights that stay on the CPU. With everything offloaded it has no effect, so keep the default. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| load_mode | auto, none, mmap, mlock, mmap+mlock, dio | ['auto', 'none', 'mmap'] | Load mode doesn't change steady-state generation once the weights are on the GPU. I dropped mlock and dio because they can fail to load (memlock limits, direct I/O on a /mnt/c path) without any possible upside. |

## Unchanged (full range): cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, no_host, no_op_offload, poll, prio, threads, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
