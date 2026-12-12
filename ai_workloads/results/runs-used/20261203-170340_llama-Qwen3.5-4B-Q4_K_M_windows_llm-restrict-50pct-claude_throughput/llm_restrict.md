# 20261203-170340_llama-Qwen3.5-4B-Q4_K_M_windows_llm-restrict-50pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 16.4 s (+0 s waiting on failed attempts, not counted); tokens: 29553 in, 1699 out (of which 653 thinking); cost: $0.2572 (API list price; billed to the Claude subscription)
- history: <project>/LLMTune/ai_workloads/runs/20261203-170340_llama-Qwen3.5-4B-Q4_K_M_windows_llm-restrict-50pct-claude_throughput/trials.jsonl (32 evaluations of this run); profile: none
- system prompt: <project>/LLMTune/ai_workloads/prompts/my-prompt.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| vk_disable_host_visible_vidmem | False | True | Doubles tg_tps (~36.6 -> ~79.9) consistently across trials. |
| vk_prefer_host_memory | False | False | Every trial with this enabled timed out on this discrete GPU. |
| no_kv_offload | False | False | KV on host collapses tg (13.6 t/s) or times out. |
| device | Vulkan0 | Vulkan0 | Only available device. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| n_gpu_layers | 0..99 | 40..99 | ngl=43 already matches full offload; ngl 21 halved tg and ngl 9 timed out. Partial offload is never competitive. |

## Unchanged (full range): batch, cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, load_mode, no_host, no_op_offload, poll, prio, repack, threads, ubatch, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_mmvq, vk_force_mmvq
