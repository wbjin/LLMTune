# 20261130-034604_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 22.2 s; tokens: 24509 in, 2236 out (of which 1123 thinking); cost: $0.2304 (API list price; billed to the Claude subscription)
- history: <project>/LLMTune/ai_workloads/runs/20261130-034604_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20pct-claude_throughput/warmup/trials.jsonl; profile: none
- system prompt: runs/prompt-tests/prompts/p2-disasters.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| no_kv_offload | False | False | KV cache on host cut tg to ~0.33 of baseline (evals 3, 20) for this fully GPU-resident model. |
| vk_prefer_host_memory | False | False | Every run with host-preferred buffers scored ~0.12 on this discrete GPU (evals 4, 12, 18, 25). |
| vk_disable_mmvq | False | False | Prevents the forbidden disable_mmvq+force_mmvq pair, which wasted 5 evals. Disabling showed no gain (eval 14 ~0.975), and force_mmvq stays searchable. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| batch | 32..4096 (pow2) | 512..4096 | Avoids the ubatch>batch rejections (6 wasted evals). batch only affects prompt processing, not the tg score. |
| n_gpu_layers | 0..99 | 20..99 | The ~0.8B model fits fully in VRAM. Leaving many layers on the CPU would push tg well below half of the GPU baseline. |

## Unchanged (full range): cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, device, flash_attn, load_mode, no_host, no_op_offload, poll, prio, repack, threads, ubatch, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_force_mmvq
