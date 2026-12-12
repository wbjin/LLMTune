# 20261130-023635_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 20.8 s; tokens: 21573 in, 1950 out (of which 1078 thinking); cost: $0.2002 (API list price; billed to the Claude subscription)
- history: runs/20261121-045310_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20iter-claude_throughput/warmup/trials.jsonl; profile: none
- system prompt: runs/prompt-tests/prompts/p0-current.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| device | Vulkan0 | Vulkan0 | Only one allowed value. |
| no_kv_offload | False | False | KV on host with a discrete GPU collapses tg (~35 vs ~180-200 t/s in warmup); no plausible gain. |
| vk_prefer_host_memory | False | False | Discrete dGPU, not UMA; host memory buffers gave ~10-14 t/s tg vs ~180-200. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| n_gpu_layers | 0..99 | 40..99 | 0.8B model has <40 layers so all values here mean full offload; partial offload (CPU layers) was 5-7x slower in warmup. |

## Unchanged (full range): batch, cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, load_mode, no_host, no_op_offload, poll, prio, repack, threads, ubatch, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
