# 20261204-081404_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-35pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 11.3 s (+0 s waiting on failed attempts, not counted); tokens: 42529 in, 1138 out (of which 625 thinking); cost: $0.3630 (API list price; billed to the Claude subscription)
- history: <project>/LLMTune/ai_workloads/runs/20261204-081404_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-35pct-claude_throughput/trials.jsonl (50 evaluations of this run); profile: none
- system prompt: <project>/LLMTune/ai_workloads/prompts/my-prompt.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| no_kv_offload | False | False | Keeping the KV cache on the host roughly halved token generation (scores 0.42 to 0.51) in evals 13, 37 and 46. |
| vk_prefer_host_memory | False | False | The RX 6750 XT is a discrete GPU, not an integrated one that shares system memory. Every trial with this enabled (evals 6, 35, 42, 44, 47, 50) hit the 65 s timeout. |
| device | Vulkan0 | Vulkan0 | This is the only device available. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| n_gpu_layers | 0..99 | 33..99 | Llama-3.1-8B has 32 layers plus the output layer. Partial offload either collapsed throughput (ngl 32 scored 0.41) or timed out (ngl 8 and 19). Every value of 33 or more loads the full model onto the GPU and scored about 1.0. |
| load_mode | auto, none, mmap, mlock, mmap+mlock, dio | ['auto', 'none', 'mmap', 'mmap+mlock', 'dio'] | mlock crashed at load with GGML_ASSERT(addr) in eval 25, so it can never produce a result. |

## Unchanged (full range): batch, cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, no_host, no_op_offload, poll, prio, repack, threads, ubatch, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
