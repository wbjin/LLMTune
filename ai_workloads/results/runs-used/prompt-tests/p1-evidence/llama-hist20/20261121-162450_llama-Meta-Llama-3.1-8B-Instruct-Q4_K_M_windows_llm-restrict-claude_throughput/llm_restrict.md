# 20261121-162450_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 24.4 s; tokens: 20594 in, 2290 out (of which 1128 thinking); cost: $0.1997 (API list price; billed to the Claude subscription)
- history: runs/20261121-035009_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-20iter-claude_throughput/warmup/trials.jsonl; profile: none
- system prompt: runs/prompt-tests/prompts/p1-evidence.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| n_gpu_layers | 99 | 99 | Llama-3.1-8B has 32 layers (+output); any ngl>=33 is full offload (evals 18 ngl=50 and 12 ngl=99 score identically ~1.0-1.04). Partial offload runs (ngl 10/20/54) measured 2.8-4.5 tg t/s vs ~65 full-GPU; CPU-resident layers on DDR4 cannot compete. |
| vk_prefer_host_memory | False | False | Discrete RX 6750 XT with 12 GB VRAM; host memory is accessed over PCIe at a fraction of VRAM bandwidth. Every run with it on (evals 3,4,6) scored 0.04-0.07. |
| device | Vulkan0 | Vulkan0 | Only value in domain. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|

## Unchanged (full range): batch, cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, load_mode, no_host, no_kv_offload, no_op_offload, poll, prio, repack, threads, ubatch, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
