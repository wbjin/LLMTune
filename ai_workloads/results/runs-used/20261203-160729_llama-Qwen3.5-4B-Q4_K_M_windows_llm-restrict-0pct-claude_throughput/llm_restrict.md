# 20261203-160729_llama-Qwen3.5-4B-Q4_K_M_windows_llm-restrict-0pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 13.2 s (+0 s waiting on failed attempts, not counted); tokens: 7444 in, 1375 out (of which 631 thinking); cost: $0.0870 (API list price; billed to the Claude subscription)
- history: none (0 evaluations of this run); profile: none
- system prompt: <project>/LLMTune/ai_workloads/prompts/my-prompt.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| n_gpu_layers | 99 | 99 | The 4B Q4_K_M model (~2.7 GB) fits easily in the 12 GB RX 6750 XT. Moving any layers to the CPU would sharply lower token-generation speed. |
| no_kv_offload | False | False | Keeping the KV cache in host memory over PCIe/WSL would slow every decode step, and there is plenty of VRAM to hold it. |
| vk_prefer_host_memory | False | False | This is a discrete GPU, not one that shares system RAM. Putting buffers in host memory would make generation limited by PCIe bandwidth and very slow. |
| repack | True | True | All weights are on the GPU, so CPU repacking has almost no effect. Pinning it to the default shrinks the search space. |
| cpu_tiled_mm | False | False | CPU matrix-multiply path is unused when the model is fully offloaded. Pinned to the default to shrink the search space. |
| cpu_disable_fusion | False | False | Only affects the CPU backend, which does almost no work with full offload. Pinned to the default. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| ubatch | 32..2048 (pow2) | 128..2048 | Very small ubatch values only slow prompt processing, which wastes benchmark time and risks the timeout. They do not affect the token-generation score. |
| batch | 32..4096 (pow2) | 128..4096 | Very small batch values only slow prompt processing, which wastes time without improving the token-generation score. |
| load_mode | auto, none, mmap, mlock, mmap+mlock, dio | ['auto', 'mmap', 'none'] | Load mode mainly affects loading, not generation speed. The mlock options may fail because of memlock limits under Windows/WSL, and dio adds risk for no gain. |

## Unchanged (full range): cpu_mask, cpu_strict, device, flash_attn, no_host, no_op_offload, poll, prio, threads, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
