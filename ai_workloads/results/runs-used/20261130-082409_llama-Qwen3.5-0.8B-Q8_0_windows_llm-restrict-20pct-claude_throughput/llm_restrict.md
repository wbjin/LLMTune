# 20261130-082409_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 18.0 s; tokens: 24690 in, 1770 out (of which 785 thinking); cost: $0.2215 (API list price; billed to the Claude subscription)
- history: <project>/LLMTune/ai_workloads/runs/20261130-082409_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20pct-claude_throughput/warmup/trials.jsonl; profile: none
- system prompt: runs/prompt-tests/prompts/p0-current.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| device | Vulkan0 | Vulkan0 | Only allowed value. |
| no_kv_offload | False | False | Moving the KV cache to host memory on a discrete GPU puts attention on the CPU. Trials 11 and 12 dropped generation speed to about 0.33-0.35x baseline; there is no way this helps. |
| vk_prefer_host_memory | False | False | Only useful on integrated GPUs that share memory with the CPU. On the RX 6750 XT the GPU reads weights over PCIe; trials 5, 10 and 23 scored about 0.15x. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| n_gpu_layers | 0..99 | 0..48 | The 0.8B model probably has fewer than 48 layers, so any value above its layer count means all layers on the GPU (55, 77, 97 and 99 all scored about 1.0). This range keeps every distinct partial-offload setting. |

## Unchanged (full range): batch, cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, load_mode, no_host, no_op_offload, poll, prio, repack, threads, ubatch, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
