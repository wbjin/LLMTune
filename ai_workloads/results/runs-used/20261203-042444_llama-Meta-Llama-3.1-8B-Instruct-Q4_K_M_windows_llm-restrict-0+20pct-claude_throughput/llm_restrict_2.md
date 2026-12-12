# 20261203-042444_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-0+20pct-claude_throughput (restrict call 2 of 2)

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 17.8 s (+0 s waiting on failed attempts, not counted); tokens: 23563 in, 2060 out (of which 693 thinking); cost: $0.2165 (API list price; billed to the Claude subscription)
- history: <project>/LLMTune/ai_workloads/runs/20261203-042444_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-0+20pct-claude_throughput/trials.jsonl (22 evaluations of this run); profile: none
- system prompt: <project>/LLMTune/ai_workloads/prompts/my-prompt.txt (exact text in request_2.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| n_gpu_layers | 99 | 99 | 8B Q4_K_M (~4.9GB) fits fully in 12GB VRAM; any partial offload drastically cuts tg throughput. |
| no_kv_offload | False | False | KV cache on host forces PCIe traffic every token on a discrete GPU; large tg slowdown. |
| vk_prefer_host_memory | False | False | Only useful for UMA iGPUs; on a discrete RX 6750 XT it puts buffers in slow system RAM. |
| device | Vulkan0 | Vulkan0 | Only device available. |
| vk_disable_fusion | False | False | Disabling fusion measurably lowered tg (69.3 vs 72.3 in otherwise identical config). |
| repack | True | False | CPU-only weight layout; no weights on CPU with full offload, so neutral — pin to shrink space. |
| cpu_tiled_mm | False | False | CPU matmul path unused with full GPU offload; neutral. |
| cpu_disable_fusion | False | False | CPU graph fusion irrelevant with full GPU offload; neutral. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|

## Unchanged (full range): batch, cpu_mask, cpu_strict, flash_attn, load_mode, no_host, no_op_offload, poll, prio, threads, ubatch, vk_disable_async, vk_disable_f16, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
