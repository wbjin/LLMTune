# 20261203-145551_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-10pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 22.1 s (+0 s waiting on failed attempts, not counted); tokens: 18648 in, 2279 out (of which 1185 thinking); cost: $0.1815 (API list price; billed to the Claude subscription)
- history: <project>/LLMTune/ai_workloads/runs/20261203-145551_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-10pct-claude_throughput/trials.jsonl (15 evaluations of this run); profile: none
- system prompt: <project>/LLMTune/ai_workloads/prompts/my-prompt.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| device | Vulkan0 | Vulkan0 | Only available device. |
| n_gpu_layers | 99 | 99 | The 0.8B Q8 model fits easily in 12 GB of GPU memory, and putting every layer on the GPU is clearly best for generation speed. Partial offload (ngl 8 or 63) was very slow in earlier runs, and every value at or above the layer count behaves the same. |
| no_kv_offload | False | False | Keeping the attention cache in system memory gave 0.11–0.44x the default speed in runs 4, 5 and 11. The cache should stay on the GPU. |
| vk_prefer_host_memory | False | False | This option is meant for integrated GPUs. Here it cut speed to about 0.15x in run 15, even with the attention cache on the GPU, and to 0.11x in run 11. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|

## Unchanged (full range): batch, cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, load_mode, no_host, no_op_offload, poll, prio, repack, threads, ubatch, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
