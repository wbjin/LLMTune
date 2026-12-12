# 20261203-035254_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-20+50pct-claude_throughput (restrict call 1 of 2)

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 14.0 s (+0 s waiting on failed attempts, not counted); tokens: 19529 in, 1502 out (of which 617 thinking); cost: $0.1730 (API list price; billed to the Claude subscription)
- history: <project>/LLMTune/ai_workloads/runs/20261203-035254_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-20+50pct-claude_throughput/trials.jsonl (17 evaluations of this run); profile: none
- system prompt: <project>/LLMTune/ai_workloads/prompts/my-prompt.txt (exact text in request_1.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| n_gpu_layers | 99 | 99 | 8B Q4_K_M (~4.9GB) fits fully in 12GB VRAM; every partial-offload trial timed out. Values >=33 are equivalent. |
| no_kv_offload | False | False | KV on host halved tg_tps (score 0.51). |
| vk_prefer_host_memory | False | False | Discrete GPU; host-memory buffers force weight reads over PCIe; all trials with it timed out, even with full offload. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|

## Unchanged (full range): batch, cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, device, flash_attn, load_mode, no_host, no_op_offload, poll, prio, repack, threads, ubatch, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
