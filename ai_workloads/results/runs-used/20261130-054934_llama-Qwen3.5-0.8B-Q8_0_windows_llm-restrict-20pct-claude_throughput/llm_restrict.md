# 20261130-054934_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 13.4 s; tokens: 24348 in, 1312 out (of which 843 thinking); cost: $0.2078 (API list price; billed to the Claude subscription)
- history: <project>/LLMTune/ai_workloads/runs/20261130-054934_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20pct-claude_throughput/warmup/trials.jsonl; profile: none
- system prompt: runs/prompt-tests/prompts/my-prompt.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| vk_prefer_host_memory | False | False | On a discrete RX 6750 XT every run with this enabled (evals 3, 7, 13) fell to about 14.4 tg t/s, roughly 0.15x baseline. Host memory only helps on shared-memory integrated GPUs. |
| no_kv_offload | False | False | Keeping the KV cache in host memory cut throughput to 0.28-0.36x in every trial (evals 5, 6, 10, 14). The cache is tiny and easily fits in the 12 GB of VRAM. |
| device | Vulkan0 | Vulkan0 | Vulkan0 is the only allowed value. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| n_gpu_layers | 0..99 | 32..99 | This 0.8B model has about 24-28 layers, so 32 or more offloads every layer to the GPU (eval 22 with ngl=34 matched baseline). Lower values would run layers on the CPU, which is much slower when the whole model fits easily in VRAM. |

## Unchanged (full range): batch, cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, load_mode, no_host, no_op_offload, poll, prio, repack, threads, ubatch, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
