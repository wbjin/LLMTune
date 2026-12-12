# 20261203-032112_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-50pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 13.7 s (+0 s waiting on failed attempts, not counted); tokens: 36144 in, 1514 out (of which 789 thinking); cost: $0.3194 (API list price; billed to the Claude subscription)
- history: <project>/LLMTune/ai_workloads/runs/20261203-032112_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-50pct-claude_throughput/trials.jsonl (41 evaluations of this run); profile: none
- system prompt: <project>/LLMTune/ai_workloads/prompts/my-prompt.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| n_gpu_layers | 99 | 99 | Full offload of the 8B model (33 layers) to the 12 GB GPU is clearly best. Partial offload (eval 3, ngl=30) dropped generation speed to 0.27x or caused timeouts. |
| no_kv_offload | False | False | Keeping the KV cache on the host roughly halved generation speed in every trial (about 0.51x in evals 9, 20, 22, 35, 40). |
| vk_prefer_host_memory | False | False | Only helps integrated GPUs that share system memory. On this discrete GPU every trial with it on hit the 65 s timeout (evals 24, 26, 34, 38, 39). |
| device | Vulkan0 | Vulkan0 | Only one device is available. |
| vk_disable_mmvq | False | False | Turning it on was consistently slightly slower (0.95-0.98x). Pinning it off also removes the forbidden combination with vk_force_mmvq, which wasted several evaluations. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| batch | 32..4096 (pow2) | 512..4096 | Barely affects generation speed. Small batch values caused many wasted 'ubatch > batch' constraint failures. |
| ubatch | 32..2048 (pow2) | 64..512 | Mostly affects prompt processing, not generation speed. Capping it at 512 keeps ubatch <= batch so no evaluations fail the constraint. ubatch=32 appeared in a timed-out trial. |
| load_mode | auto, none, mmap, mlock, mmap+mlock, dio | ['auto', 'none', 'mmap', 'dio'] | Load mode has no effect on generation speed. mlock modes need a locked-memory limit and caused a GGML_ASSERT crash in eval 6. |

## Unchanged (full range): cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, no_host, no_op_offload, poll, prio, repack, threads, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_force_mmvq
