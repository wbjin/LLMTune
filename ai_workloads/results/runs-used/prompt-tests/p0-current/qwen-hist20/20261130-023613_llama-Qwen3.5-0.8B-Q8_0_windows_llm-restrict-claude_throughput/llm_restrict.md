# 20261130-023613_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 20.8 s; tokens: 21573 in, 1939 out (of which 895 thinking); cost: $0.2000 (API list price; billed to the Claude subscription)
- history: runs/20261121-045310_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20iter-claude_throughput/warmup/trials.jsonl; profile: none
- system prompt: runs/prompt-tests/prompts/p0-current.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| device | Vulkan0 | Vulkan0 | Only allowed value. |
| no_kv_offload | False | False | Host-resident KV cache on a discrete GPU cut tg to ~11-36 t/s vs ~97-204 with it off in every warmup trial; no plausible gain. |
| vk_prefer_host_memory | False | False | On a discrete RX 6750 XT, host-memory buffers collapsed tg to ~11-14 t/s; only useful on UMA iGPUs. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| n_gpu_layers | 0..99 | 20..99 | Small 0.8B model fits fully on a 12 GB GPU; partial offload (5-51 layers seen) pushes layers to CPU and drastically lowers tg. Lower bound kept conservative since exact layer count (~24-28) is uncertain. |

## Unchanged (full range): batch, cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, load_mode, no_host, no_op_offload, poll, prio, repack, threads, ubatch, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
