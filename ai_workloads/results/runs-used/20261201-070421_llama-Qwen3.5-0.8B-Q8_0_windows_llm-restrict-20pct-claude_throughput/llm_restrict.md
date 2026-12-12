# 20261201-070421_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 15.4 s (+0 s waiting on failed attempts, not counted); tokens: 18866 in, 1471 out (of which 870 thinking); cost: $0.1671 (API list price; billed to the Claude subscription)
- history: <project>/LLMTune/ai_workloads/runs/20261201-070421_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20pct-claude_throughput/trials.jsonl (16 evaluations of this run); profile: none
- system prompt: <project>/LLMTune/ai_workloads/prompts/my-prompt.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| vk_prefer_host_memory | False | False | Every run with it set to true dropped to about 14.5 tg t/s (about 0.15x), even with full offload (eval 15). On a discrete GPU, weights end up being read over PCIe. |
| no_kv_offload | False | False | Keeping the KV cache on the host forces PCIe traffic on every token. The runs with it enabled were among the worst. |
| n_gpu_layers | 99 | 99 | A 0.8B Q8 model easily fits in 12 GB of VRAM. Partial offload cut throughput to 0.33x or less (evals 10 and 14). Every value at or above the layer count behaves the same. |
| device | Vulkan0 | Vulkan0 | This is the only device available. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| threads | 1..32 | 4..16 | With full GPU offload, the CPU threads only handle a little host-side work. Very low counts or SMT oversubscription can only add sync overhead. |
| batch | 32..4096 (pow2) | 512..4096 | n_prompt is 512. Keeping batch at 512 or above avoids wasted runs that break the ubatch > batch rule, and batch has little effect on tg. |
| ubatch | 32..2048 (pow2) | 64..512 | Capped at 512 so it can never exceed batch. ubatch mainly affects prompt processing, not tg. |

## Unchanged (full range): cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, load_mode, no_host, no_op_offload, poll, prio, repack, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
