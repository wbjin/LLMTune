# 20261204-030425_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-10pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 12.9 s (+0 s waiting on failed attempts, not counted); tokens: 19563 in, 1266 out (of which 659 thinking); cost: $0.1818 (API list price; billed to the Claude subscription)
- history: <project>/LLMTune/ai_workloads/runs/20261204-030425_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-10pct-claude_throughput/trials.jsonl (17 evaluations of this run); profile: none
- system prompt: <project>/LLMTune/ai_workloads/prompts/my-prompt.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| n_gpu_layers | 99 | 99 | The 8B Q4_K_M model is about 4.9 GB, so it fits fully in the 12 GB RX 6750 XT. Offloading only some layers forces token generation through CPU and RAM and badly hurts tg_tps (evals 5 and 6 ran at 0.38–0.49× baseline). |
| vk_prefer_host_memory | False | False | This only helps on integrated GPUs that share system memory, and this is a discrete card. All four timeouts (evals 2, 11, 16 and 17) had this set to true. |
| no_kv_offload | False | False | Keeping the KV cache on the host makes every generated token's attention cross PCIe, which roughly halves tg_tps (eval 5). |
| device | Vulkan0 | Vulkan0 | This is the only device available. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| batch | 32..4096 (pow2) | 512..4096 | The score is tg_tps only, so batch has little effect on it. Keeping batch at 512 or above, together with the ubatch cap of 512, makes the ubatch > batch rule impossible to break. That rule wasted several earlier evals. |
| ubatch | 32..2048 (pow2) | 32..512 | Larger ubatch values mainly help prompt processing, which isn't scored. Capping it at 512 means ubatch can never exceed batch, so no evals are lost to that rule. |

## Unchanged (full range): cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, load_mode, no_host, no_op_offload, poll, prio, repack, threads, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
