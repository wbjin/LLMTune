# 20261130-024335_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 16.8 s; tokens: 21360 in, 1478 out (of which 965 thinking); cost: $0.1907 (API list price; billed to the Claude subscription)
- history: runs/20261121-045310_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20iter-claude_throughput/warmup/trials.jsonl; profile: none
- system prompt: runs/prompt-tests/prompts/p3-short.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| n_gpu_layers | 99 | 99 | Every partial-offload trial (ngl 5–57) got 0.15–0.22× baseline. 87, 88, 95 and 99 all cover the whole 0.8B model and behave the same, so 99 loses nothing. |
| no_kv_offload | False | False | Keeping the KV cache on the host dropped tg to about 35 t/s (evals 10, 18, 20), even with the otherwise best settings. The KV cache needs to stay on the discrete GPU. |
| vk_prefer_host_memory | False | False | This is a discrete RX 6750 XT, not an integrated GPU. Every trial with host memory preferred got 0.11–0.15×. |
| vk_disable_host_visible_vidmem | False | True | Every good config (178–204 t/s, evals 7, 9, 12, 17) has this set. Full-offload configs without it stay at about 87–97 t/s (seed, eval 19). This setting is what gives the roughly 2× gain. |
| device | Vulkan0 | Vulkan0 | It is the only device available. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|

## Unchanged (full range): batch, cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, load_mode, no_host, no_op_offload, poll, prio, repack, threads, ubatch, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_mmvq, vk_force_mmvq
