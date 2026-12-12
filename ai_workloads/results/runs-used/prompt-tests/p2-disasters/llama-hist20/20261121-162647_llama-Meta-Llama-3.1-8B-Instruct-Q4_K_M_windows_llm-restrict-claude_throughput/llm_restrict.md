# 20261121-162647_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 15.2 s; tokens: 20536 in, 1257 out (of which 674 thinking); cost: $0.1790 (API list price; billed to the Claude subscription)
- history: runs/20261121-035009_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-20iter-claude_throughput/warmup/trials.jsonl; profile: none
- system prompt: runs/prompt-tests/prompts/p2-disasters.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| vk_prefer_host_memory | False | False | On a discrete RX 6750 XT this puts weights/buffers in system RAM. It was set in every run that dropped below 0.07x. |
| no_kv_offload | False | False | Keeping the KV cache on the host moves attention to the CPU or across PCIe for every token. It was set in the failed low-tg runs and is expected to cut tg far below baseline. |
| device | Vulkan0 | Vulkan0 | This is the only device available. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| n_gpu_layers | 0..99 | 33..99 | Llama-3.1-8B has 32 repeating layers plus the output layer, so anything below 33 is partial offload. Partial offload (ngl 10/20) gave only about 0.06x, while ngl 50 and 99 matched or beat baseline. |
| batch | 32..4096 (pow2) | 512..4096 | Batch size barely affects tg. Keeping batch at 512 or above, with ubatch at 512 or below, means the ubatch<=batch constraint always holds, so no evals are wasted on constraint failures. |
| ubatch | 32..2048 (pow2) | 32..512 | This mostly affects prompt processing and is capped at 512 so it never exceeds batch. Smaller values cost tg only marginally (ub128 scored 0.99). |

## Unchanged (full range): cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, load_mode, no_host, no_op_offload, poll, prio, repack, threads, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
