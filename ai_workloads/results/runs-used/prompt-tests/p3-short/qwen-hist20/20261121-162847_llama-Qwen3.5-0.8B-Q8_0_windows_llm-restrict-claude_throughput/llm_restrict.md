# 20261121-162847_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 17.0 s; tokens: 21359 in, 1411 out (of which 942 thinking); cost: $0.1894 (API list price; billed to the Claude subscription)
- history: runs/20261121-045310_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20iter-claude_throughput/warmup/trials.jsonl; profile: none
- system prompt: runs/prompt-tests/prompts/p3-short.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| vk_disable_host_visible_vidmem | False | True | Every full-GPU run with this on reached 178-204 tg t/s, and every run with it off stayed at or below about 97 t/s (baseline 97, eval 19 got 87). It is the main lever and roughly doubles tg. |
| no_kv_offload | False | False | Keeping the KV cache on the host cut tg to about 35 t/s or less (evals 10, 18, 20), even with otherwise good settings. |
| vk_prefer_host_memory | False | True | Placeholder entry, the value used is false: preferring host memory on this discrete GPU dropped tg to about 10-14 t/s (evals 6, 11, 20). |
| n_gpu_layers | 99 | 99 | The 0.8B model has far fewer than 99 layers, so 99 offloads everything, and every value at or above the layer count behaves the same. Partial offload (5-14 layers) cut tg to about 22 t/s. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|

## Unchanged (full range): batch, cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, device, flash_attn, load_mode, no_host, no_op_offload, poll, prio, repack, threads, ubatch, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_mmvq, vk_force_mmvq
