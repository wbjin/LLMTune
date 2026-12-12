# 20261130-023155_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 14.9 s; tokens: 7456 in, 1292 out (of which 430 thinking); cost: $0.0722 (API list price; billed to the Claude subscription)
- history: none; profile: none
- system prompt: runs/prompt-tests/prompts/my-prompt.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| n_gpu_layers | 99 | 99 | 0.8B model easily fits in 12GB VRAM; any partial offload forces CPU layers and drastically lowers tg throughput. |
| no_kv_offload | False | False | Keeping KV cache on host adds PCIe traffic per token on a discrete GPU; clearly harmful. |
| vk_prefer_host_memory | False | False | Discrete GPU: host memory buffers drastically reduce bandwidth; only useful on UMA iGPUs. |
| vk_disable_f16 | False | False | RX 6750 XT supports fast fp16; disabling forces slower fp32 shader paths. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|

## Unchanged (full range): batch, cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, device, flash_attn, load_mode, no_host, no_op_offload, poll, prio, repack, threads, ubatch, vk_disable_async, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
