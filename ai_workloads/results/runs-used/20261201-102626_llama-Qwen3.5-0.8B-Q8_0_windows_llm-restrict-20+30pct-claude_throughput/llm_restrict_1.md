# 20261201-102626_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20+30pct-claude_throughput (restrict call 1 of 2)

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 24.5 s (+0 s waiting on failed attempts, not counted); tokens: 31187 in, 2652 out (of which 1482 thinking); cost: $0.2893 (API list price; billed to the Claude subscription)
- history: <project>/LLMTune/ai_workloads/runs/20261201-102626_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20+30pct-claude_throughput/trials.jsonl (33 evaluations of this run); profile: none
- system prompt: <project>/LLMTune/ai_workloads/prompts/my-prompt.txt (exact text in request_1.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| n_gpu_layers | 99 | 99 | 0.8B model fits easily in 12GB VRAM; partial offload (ngl 2, 14) collapsed tg to ~17-23 t/s. All values >= layer count are equivalent, so pin full offload. |
| no_kv_offload | False | False | KV on host dropped tg from ~96 to ~31 t/s in evals 6 and 8. |
| vk_prefer_host_memory | False | False | Discrete GPU; host-memory buffers dropped tg to ~14-17 t/s (evals 21, 32, 33). |
| vk_disable_mmvq | False | False | Disabling MMVQ never helped (0.91-0.95), and the best configs (~1.95x) use force_mmvq. Pinning also removes the frequent disable/force conflict. |
| device | Vulkan0 | Vulkan0 | Only available device. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|

## Unchanged (full range): batch, cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, load_mode, no_host, no_op_offload, poll, prio, repack, threads, ubatch, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_force_mmvq
