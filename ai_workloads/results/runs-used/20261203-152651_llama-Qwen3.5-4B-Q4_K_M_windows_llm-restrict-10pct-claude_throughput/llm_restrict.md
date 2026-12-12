# 20261203-152651_llama-Qwen3.5-4B-Q4_K_M_windows_llm-restrict-10pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 14.8 s (+0 s waiting on failed attempts, not counted); tokens: 12872 in, 1498 out (of which 744 thinking); cost: $0.1197 (API list price; billed to the Claude subscription)
- history: <project>/LLMTune/ai_workloads/runs/20261203-152651_llama-Qwen3.5-4B-Q4_K_M_windows_llm-restrict-10pct-claude_throughput/trials.jsonl (8 evaluations of this run); profile: none
- system prompt: <project>/LLMTune/ai_workloads/prompts/my-prompt.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| n_gpu_layers | 99 | 99 | 4B Q4_K_M (~2.7GB) fits easily in 12GB VRAM; partial offload moves layers to CPU and sharply reduces tg throughput. |
| no_kv_offload | False | False | KV cache on host roughly halved tg (eval 5: 0.51 score). |
| vk_prefer_host_memory | False | False | Discrete GPU: host-memory buffers go over PCIe, severe slowdown (eval 8 timed out). |
| device | Vulkan0 | Vulkan0 | Only available device. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|

## Unchanged (full range): batch, cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, load_mode, no_host, no_op_offload, poll, prio, repack, threads, ubatch, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
