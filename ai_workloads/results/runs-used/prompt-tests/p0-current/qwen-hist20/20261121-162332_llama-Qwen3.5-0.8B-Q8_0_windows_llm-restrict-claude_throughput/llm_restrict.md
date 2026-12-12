# 20261121-162332_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 23.8 s; tokens: 21574 in, 2068 out (of which 979 thinking); cost: $0.2026 (API list price; billed to the Claude subscription)
- history: runs/20261121-045310_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20iter-claude_throughput/warmup/trials.jsonl; profile: none
- system prompt: runs/prompt-tests/prompts/p0-current.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| device | Vulkan0 | Vulkan0 | Only allowed value. |
| no_kv_offload | False | False | KV cache on host collapses tg (10-36 t/s vs 97 baseline / 200 best) on a discrete GPU with ample VRAM; no plausible gain. |
| vk_prefer_host_memory | False | False | Host-memory buffers on a discrete dGPU go over PCIe; observed tg ~10-14 t/s. Only useful on UMA iGPUs. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| n_gpu_layers | 0..99 | 24..99 | 0.8B model fits entirely in 12 GB VRAM; low partial offload pushes tg onto CPU (ngl=5 gave 22 t/s). Keep values around/above layer count so full offload and near-full remain searchable. |

## Unchanged (full range): batch, cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, load_mode, no_host, no_op_offload, poll, prio, repack, threads, ubatch, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
