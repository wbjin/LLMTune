# 20261201-032038_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 18.0 s (+0 s waiting on failed attempts, not counted); tokens: 23273 in, 1939 out (of which 934 thinking); cost: $0.2117 (API list price; billed to the Claude subscription)
- history: <project>/LLMTune/ai_workloads/runs/20261201-032038_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20pct-claude_throughput/trials.jsonl (20 evaluations of this run); profile: none
- system prompt: <project>/LLMTune/ai_workloads/prompts/my-prompt.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| vk_disable_host_visible_vidmem | False | True | All ~200 t/s runs had it on; runs with it off (evals 11,14,19) stayed at ~95 t/s baseline level. |
| no_kv_offload | False | False | KV cache on host collapsed tg to 10-32 t/s in every trial (evals 2,3,8,9,10,12). |
| vk_prefer_host_memory | False | False | Discrete 12GB GPU; trials with host memory preferred dropped to ~10 t/s. |
| n_gpu_layers | 99 | 99 | Partial offload (ngl 18) cut tg sharply; ngl 32 already gives full offload, so any value >= layer count is equivalent and searching it is wasted. |
| device | Vulkan0 | Vulkan0 | Only device available. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|

## Unchanged (full range): batch, cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, load_mode, no_host, no_op_offload, poll, prio, repack, threads, ubatch, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_mmvq, vk_force_mmvq
