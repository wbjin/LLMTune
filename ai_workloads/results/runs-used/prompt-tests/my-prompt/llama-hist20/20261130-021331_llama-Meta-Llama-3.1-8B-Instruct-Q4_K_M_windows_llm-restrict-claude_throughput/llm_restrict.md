# 20261130-021331_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 10.8 s; tokens: 20897 in, 834 out (of which 443 thinking); cost: $0.1706 (API list price; billed to the Claude subscription)
- history: runs/20261121-035009_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-20iter-claude_throughput/warmup/trials.jsonl; profile: none
- system prompt: runs/prompt-tests/prompts/my-prompt-v2.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| no_kv_offload | False | False | Model plus KV cache fits easily in 12 GB of VRAM. Keeping the KV cache on the host makes every token cross PCIe, which only slows generation. |
| vk_prefer_host_memory | False | False | This is a discrete GPU, not an integrated one that shares system memory. Putting buffers in host memory caused the very low scores (~0.04-0.07) in earlier trials. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| n_gpu_layers | 0..99 | 33..99 | Llama-3.1-8B has 32 layers plus the output layer, so 33 or more puts the whole model on the GPU. Partial offload (10-54 layers) gave 0.04-0.07x of baseline. At 33 or above, results are all the same and close to the best. |

## Unchanged (full range): batch, cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, device, flash_attn, load_mode, no_host, no_op_offload, poll, prio, repack, threads, ubatch, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
