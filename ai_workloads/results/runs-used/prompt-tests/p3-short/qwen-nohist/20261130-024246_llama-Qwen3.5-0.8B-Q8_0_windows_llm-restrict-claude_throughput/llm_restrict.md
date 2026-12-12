# 20261130-024246_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 16.5 s; tokens: 7005 in, 1501 out (of which 623 thinking); cost: $0.0763 (API list price; billed to the Claude subscription)
- history: none; profile: none
- system prompt: runs/prompt-tests/prompts/p3-short.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| n_gpu_layers | 99 | 99 | 0.8B Q8 model fits trivially in 12GB VRAM; full offload is best for tg. |
| no_kv_offload | False | False | Host KV cache only adds PCIe traffic per token on a dGPU. |
| vk_prefer_host_memory | False | False | Discrete GPU; host memory buffers would slow generation. |
| device | Vulkan0 | Vulkan0 | Only device. |
| batch | 2048 | 2048 | Logical batch affects prompt processing only; score is tg only. |
| ubatch | 512 | 512 | Micro-batch affects prompt processing only; score is tg only. |
| repack | True | True | CPU weight repacking irrelevant with all layers on GPU. |
| cpu_tiled_mm | False | False | CPU matmul path unused with full GPU offload. |
| load_mode | auto | auto | Load method affects load time, not tg throughput; mlock variants risk failure. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|

## Unchanged (full range): cpu_disable_fusion, cpu_mask, cpu_strict, flash_attn, no_host, no_op_offload, poll, prio, threads, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
