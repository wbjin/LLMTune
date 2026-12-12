# 20261201-095430_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-10+20pct-claude_throughput (restrict call 2 of 2)

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 18.8 s (+0 s waiting on failed attempts, not counted); tokens: 34118 in, 1846 out (of which 823 thinking); cost: $0.2966 (API list price; billed to the Claude subscription)
- history: <project>/LLMTune/ai_workloads/runs/20261201-095430_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-10+20pct-claude_throughput/trials.jsonl (37 evaluations of this run); profile: none
- system prompt: <project>/LLMTune/ai_workloads/prompts/my-prompt.txt (exact text in request_2.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| vk_disable_host_visible_vidmem | False | True | Every run with this on (=true) gets ~180-207 tg t/s; every run with it off gets <=96 (baseline). It roughly doubles throughput. |
| vk_prefer_host_memory | False | False | Evals 8/9/10 with host memory preferred dropped to ~11-15 tg t/s (0.12-0.15x). This is meant for UMA iGPUs, but this card is a discrete 12GB GPU. |
| no_kv_offload | False | False | Keeping the KV cache in host memory forces PCIe transfers on every token on a discrete GPU. The model is tiny and fits fully in VRAM. |
| n_gpu_layers | 99 | 99 | A 0.8B Q8 model fits easily in 12GB of VRAM. Partial offload (e.g. eval 10, ngl=19) only adds CPU/transfer overhead. |
| device | Vulkan0 | Vulkan0 | This is the only available device. |
| vk_disable_f16 | False | False | RDNA2 has native fast FP16, so disabling it only adds slower fp32 paths with no expected benefit. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|

## Unchanged (full range): batch, cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, load_mode, no_host, no_op_offload, poll, prio, repack, threads, ubatch, vk_disable_async, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_mmvq, vk_force_mmvq
