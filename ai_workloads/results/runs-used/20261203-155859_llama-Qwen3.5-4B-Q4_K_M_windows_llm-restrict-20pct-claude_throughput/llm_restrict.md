# 20261203-155859_llama-Qwen3.5-4B-Q4_K_M_windows_llm-restrict-20pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 21.0 s (+0 s waiting on failed attempts, not counted); tokens: 17885 in, 2139 out (of which 817 thinking); cost: $0.1726 (API list price; billed to the Claude subscription)
- history: <project>/LLMTune/ai_workloads/runs/20261203-155859_llama-Qwen3.5-4B-Q4_K_M_windows_llm-restrict-20pct-claude_throughput/trials.jsonl (15 evaluations of this run); profile: none
- system prompt: <project>/LLMTune/ai_workloads/prompts/my-prompt.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| n_gpu_layers | 99 | 99 | 4B Q4_K_M (~2.7GB) fits easily in 12GB VRAM; partial offload (ngl 17/20) caused timeouts and kills tg throughput. |
| no_kv_offload | False | False | KV cache on host forces PCIe traffic every token on a discrete GPU; present in most timed-out trials. |
| vk_prefer_host_memory | False | False | Discrete GPU (not UMA); placing buffers in host memory cripples bandwidth-bound token generation; present in timed-out trials. |
| device | Vulkan0 | Vulkan0 | Only available device. |
| vk_force_mmvq | False | False | Avoids the forbidden combo with vk_disable_mmvq (wasted evals); vk_disable_mmvq remains searchable. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| ubatch | 32..2048 (pow2) | 64..2048 | ubatch=32 only slows prompt processing and raises timeout risk; tg unaffected. |
| batch | 32..4096 (pow2) | 64..4096 | batch=32 forces tiny ubatch and causes ubatch>batch constraint failures; no tg benefit. |
| threads | 1..32 | 4..32 | Full GPU offload makes CPU threads mostly host-side overhead; very low counts only risk slowdown. |

## Unchanged (full range): cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, load_mode, no_host, no_op_offload, poll, prio, repack, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq
