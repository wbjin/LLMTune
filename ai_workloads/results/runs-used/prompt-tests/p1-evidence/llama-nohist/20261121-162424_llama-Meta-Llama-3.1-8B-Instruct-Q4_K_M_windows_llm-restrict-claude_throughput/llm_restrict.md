# 20261121-162424_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 14.0 s; tokens: 7165 in, 1148 out (of which 696 thinking); cost: $0.0719 (API list price; billed to the Claude subscription)
- history: none; profile: none
- system prompt: runs/prompt-tests/prompts/p1-evidence.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| device | Vulkan0 | Vulkan0 | Only one value in the domain: the RX 6750 XT is the only device on this system. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| n_gpu_layers | 0..99 | 0..33 | Llama-3.1-8B has 32 repeating layers plus the output layer, which is 33 offloadable layers. Any value from 33 to 99 offloads everything and gives the same config, so 33 stands in for all of them. |
| batch | 32..4096 (pow2) | 32..1024 | llama-bench sets the context to n_prompt+n_gen=640, padded to about 768. For causal models llama.cpp caps n_batch at n_ctx, so 1024, 2048 and 4096 all become the same effective batch. 1024 stands in for all three. |
| ubatch | 32..2048 (pow2) | 32..1024 | ubatch is capped at the effective n_batch, which is at most about 768 here. That makes 2048 behave the same as 1024, so 1024 covers both. |

## Unchanged (full range): cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, load_mode, no_host, no_kv_offload, no_op_offload, poll, prio, repack, threads, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq, vk_prefer_host_memory
