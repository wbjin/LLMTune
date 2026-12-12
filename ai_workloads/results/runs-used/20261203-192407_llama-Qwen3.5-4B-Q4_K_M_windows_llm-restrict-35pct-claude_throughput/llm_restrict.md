# 20261203-192407_llama-Qwen3.5-4B-Q4_K_M_windows_llm-restrict-35pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 20.6 s (+0 s waiting on failed attempts, not counted); tokens: 19960 in, 2034 out (of which 674 thinking); cost: $0.1871 (API list price; billed to the Claude subscription)
- history: <project>/LLMTune/ai_workloads/runs/20261203-192407_llama-Qwen3.5-4B-Q4_K_M_windows_llm-restrict-35pct-claude_throughput/trials.jsonl (18 evaluations of this run); profile: none
- system prompt: <project>/LLMTune/ai_workloads/prompts/my-prompt.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| vk_prefer_host_memory | False | False | Present in 4 of 6 timeouts (runs 4, 7, 8, 17); the RX 6750 XT is a separate graphics card, so host memory is much slower than its own memory. |
| n_gpu_layers | 99 | 99 | The ~2.7GB model fits in 12GB of video memory. The two other timeouts used only 2 and 14 GPU layers; full offload is clearly best for generation speed. |
| no_kv_offload | False | False | Keeping the attention (KV) cache in system memory roughly halved generation speed (runs 6, 9, 13 scored 0.41–0.51); runs 8 and 15 also used it and timed out. |
| device | Vulkan0 | Vulkan0 | Only one option. |
| vk_disable_f16 | False | False | The RX 6750 XT has fast 16-bit maths; disabling it appeared in two timeouts and in run 9 (0.41). Judgement call: other harmful settings were also present in those runs. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| batch | 32..4096 (pow2) | 512..4096 | Does not affect generation speed; prevents runs wasted on ubatch > batch (evals 2, 12, 14, 16). |
| ubatch | 32..2048 (pow2) | 64..512 | Keeps ubatch <= batch at all times; mostly affects prompt processing, which is not scored. |
| threads | 1..32 | 4..32 | With the whole model on the GPU, CPU threads matter little; only the very low counts are removed. |

## Unchanged (full range): cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, load_mode, no_host, no_op_offload, poll, prio, repack, vk_disable_async, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
