# 20261203-163127_llama-Qwen3.5-4B-Q4_K_M_windows_llm-restrict-35pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 17.2 s (+0 s waiting on failed attempts, not counted); tokens: 26253 in, 1684 out (of which 740 thinking); cost: $0.2305 (API list price; billed to the Claude subscription)
- history: <project>/LLMTune/ai_workloads/runs/20261203-163127_llama-Qwen3.5-4B-Q4_K_M_windows_llm-restrict-35pct-claude_throughput/trials.jsonl (26 evaluations of this run); profile: none
- system prompt: <project>/LLMTune/ai_workloads/prompts/my-prompt.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| vk_disable_host_visible_vidmem | False | True | Every trial with this enabled got ~78-82 tg t/s vs ~36-37 without it, roughly a 2x gain. |
| vk_prefer_host_memory | False | False | All trials with this enabled (evals 4,5,8,16,19) hit the 65s timeout; this is a discrete GPU, not a UMA iGPU. |
| n_gpu_layers | 99 | 99 | The 4B model fits easily in 12 GB of VRAM. Partial offload (ngl=7) timed out, and any value at or above the layer count is the same as 99. |
| no_kv_offload | False | False | A host-resident KV cache adds PCIe traffic per token on a discrete GPU. The trials with it enabled timed out or failed. |
| device | Vulkan0 | Vulkan0 | Only one device is available. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|

## Unchanged (full range): batch, cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, load_mode, no_host, no_op_offload, poll, prio, repack, threads, ubatch, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_mmvq, vk_force_mmvq
