# 20261203-014726_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-20pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 19.8 s (+0 s waiting on failed attempts, not counted); tokens: 22840 in, 2103 out (of which 888 thinking); cost: $0.2115 (API list price; billed to the Claude subscription)
- history: <project>/LLMTune/ai_workloads/runs/20261203-014726_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-20pct-claude_throughput/trials.jsonl (21 evaluations of this run); profile: none
- system prompt: <project>/LLMTune/ai_workloads/prompts/my-prompt.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| n_gpu_layers | 99 | 99 | 8B model (~4.9GB) fits fully in 12GB VRAM; any value >=33 is full offload, lower values move layers to CPU and crater tg (timeouts seen at low ngl). |
| no_kv_offload | False | False | KV cache on host halved tg_tps (scores 0.51, 0.47). |
| vk_prefer_host_memory | False | False | Discrete GPU; placing buffers in host memory throttles to PCIe bandwidth; present in all timed-out runs. |
| device | Vulkan0 | Vulkan0 | Only device available. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| batch | 32..4096 (pow2) | 512..4096 | n_prompt=512 so batch>=512 is equivalent; ensures ubatch<=batch always, avoiding constraint-violation wasted evals. |
| ubatch | 32..2048 (pow2) | 32..512 | Values above 512 behave like 512 for a 512-token prompt; keeps ubatch<=batch. |

## Unchanged (full range): cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, load_mode, no_host, no_op_offload, poll, prio, repack, threads, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
