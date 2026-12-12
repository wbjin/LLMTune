# 20261204-071214_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-20pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 19.6 s (+0 s waiting on failed attempts, not counted); tokens: 33797 in, 1973 out (of which 771 thinking); cost: $0.3098 (API list price; billed to the Claude subscription)
- history: <project>/LLMTune/ai_workloads/runs/20261204-071214_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-20pct-claude_throughput/trials.jsonl (37 evaluations of this run); profile: none
- system prompt: <project>/LLMTune/ai_workloads/prompts/my-prompt.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| no_kv_offload | False | False | KV cache on host cut tg_tps to ~0.42-0.52x in every trial (evals 8, 13, 29). |
| vk_prefer_host_memory | False | False | Discrete 12GB dGPU (not UMA); trials with host-memory preference timed out (evals 7, 17, 37). |
| device | Vulkan0 | Vulkan0 | Only available device. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| n_gpu_layers | 0..99 | 33..99 | 8B Q4_K_M (~4.9GB) fits fully in 12GB VRAM; Llama-3.1-8B has 32 layers + output, partial offload would severely hurt tg throughput. |
| load_mode | auto, none, mmap, mlock, mmap+mlock, dio | ['auto', 'none', 'mmap'] | mlock crashes (GGML_ASSERT in llama-mmap, evals 15, 35), mmap+mlock likely same; dio only seen in timeouts/failures. Load mode doesn't affect tg_tps. |
| flash_attn | auto, on, off | ['auto', 'on', 'off'] | Kept full; off slightly lower tg but not decisively bad. |

## Unchanged (full range): batch, cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, no_host, no_op_offload, poll, prio, repack, threads, ubatch, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
