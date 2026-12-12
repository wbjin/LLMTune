# 20261203-142500_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-10pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 12.4 s (+0 s waiting on failed attempts, not counted); tokens: 14252 in, 1166 out (of which 726 thinking); cost: $0.1373 (API list price; billed to the Claude subscription)
- history: <project>/LLMTune/ai_workloads/runs/20261203-142500_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-10pct-claude_throughput/trials.jsonl (9 evaluations of this run); profile: none
- system prompt: <project>/LLMTune/ai_workloads/prompts/my-prompt.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| n_gpu_layers | 99 | 99 | A 0.8B Q8 model (~1 GB) fits easily in the 12 GB RX 6750 XT. Partial offload (evals 2, 3, 6 and 9 used 24 to 49 layers) gave 0.15 to 0.33x of baseline. Full offload is clearly best for token generation. |
| no_kv_offload | False | False | On a discrete GPU, keeping the KV cache on the host adds a PCIe round trip for every token. Every trial with nkvo=1 scored about 0.3x or less. |
| vk_prefer_host_memory | False | False | This option only helps on UMA iGPUs. On a discrete card it puts weights and buffers in system RAM across PCIe, which matches the very poor 0.15x results in evals 4 and 9. |
| device | Vulkan0 | Vulkan0 | This is the only device available. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|

## Unchanged (full range): batch, cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, load_mode, no_host, no_op_offload, poll, prio, repack, threads, ubatch, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
