# 20261204-050811_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-35pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 20.9 s (+0 s waiting on failed attempts, not counted); tokens: 49424 in, 2077 out (of which 829 thinking); cost: $0.4369 (API list price; billed to the Claude subscription)
- history: <project>/LLMTune/ai_workloads/runs/20261204-050811_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-35pct-claude_throughput/trials.jsonl (61 evaluations of this run); profile: none
- system prompt: <project>/LLMTune/ai_workloads/prompts/my-prompt.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| no_kv_offload | False | False | KV cache on host halves tg (~35 vs 69 t/s) in every trial. |
| vk_prefer_host_memory | False | False | Every trial with this on timed out (discrete GPU, host memory buffers are very slow). |
| n_gpu_layers | 99 | 99 | 8B model has 33 layers; full offload is required for good tg. All values >=33 are equivalent; partial offload only hurts on a 12GB GPU that fits the model. |
| vk_disable_mmvq | False | False | Disabling MMVQ consistently cut tg ~3-4%, and it causes many forbidden combos with vk_force_mmvq. |
| vk_disable_fusion | False | False | Fusion helps token generation; all trials with fusion disabled were 5-9% below baseline. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| threads | 1..32 | 4..32 | Model fully on GPU so threads matter little, but threads=1 was among the worst results; drop very low counts. |

## Unchanged (full range): batch, cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, device, flash_attn, load_mode, no_host, no_op_offload, poll, prio, repack, ubatch, vk_disable_async, vk_disable_f16, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_force_mmvq
