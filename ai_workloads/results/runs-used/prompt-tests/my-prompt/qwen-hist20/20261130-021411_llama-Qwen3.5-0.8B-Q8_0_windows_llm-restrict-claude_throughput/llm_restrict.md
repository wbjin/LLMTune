# 20261130-021411_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 24.8 s; tokens: 21811 in, 2352 out (of which 1159 thinking); cost: $0.2083 (API list price; billed to the Claude subscription)
- history: runs/20261121-045310_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20iter-claude_throughput/warmup/trials.jsonl; profile: none
- system prompt: runs/prompt-tests/prompts/my-prompt-v2.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| vk_prefer_host_memory | False | False | All trials with it enabled (evals 6,11,20) collapsed to ~10-14 t/s (<0.15x baseline) on this discrete GPU. |
| no_kv_offload | False | False | Keeping KV on host (evals 10,18,20) dropped tg to 10-36 t/s (<=0.37x). |
| vk_disable_host_visible_vidmem | False | True | Every high scorer (~1.83-2.09x: evals 7,9,12,17) had it on; default/off configs stayed ~0.9-1.0x. |
| n_gpu_layers | 99 | 99 | 0.8B model fits easily in 12GB VRAM; partial offload (5-14 layers) gave ~0.15-0.22x. Full offload is optimal for tg. |
| device | Vulkan0 | Vulkan0 | Only available device. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| batch | 32..4096 (pow2) | 512..4096 | Batch only affects prompt processing; small values mostly produced ubatch>batch constraint failures that wasted evaluations. |

## Unchanged (full range): cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, load_mode, no_host, no_op_offload, poll, prio, repack, threads, ubatch, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_mmvq, vk_force_mmvq
