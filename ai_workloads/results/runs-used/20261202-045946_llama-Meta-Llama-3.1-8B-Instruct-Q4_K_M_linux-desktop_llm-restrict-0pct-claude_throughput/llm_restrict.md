# 20261202-045946_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_linux-desktop_llm-restrict-0pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 13.0 s (+0 s waiting on failed attempts, not counted); tokens: 7127 in, 1293 out (of which 567 thinking); cost: $0.0829 (API list price; billed to the Claude subscription)
- history: none (0 evaluations of this run); profile: none
- system prompt: /home/USER/cloud/School/CSE592/final_project/LLMTune/ai_workloads/prompts/my-prompt.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| n_gpu_layers | 99 | 99 | 8B Q4_K_M (~4.9GB) fits fully in 12GB VRAM; any partial offload drastically lowers token-generation throughput. |
| no_kv_offload | False | False | Keeping KV cache on host forces per-token attention on CPU/PCIe transfers, clearly hurting tg. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| load_mode | auto, none, mmap, mlock, mmap+mlock, dio | ['auto', 'none', 'mmap', 'dio'] | mlock variants may fail due to ulimit -l and offer no tg benefit with weights resident on GPU. |

## Unchanged (full range): batch, cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, device, flash_attn, no_host, no_op_offload, poll, repack, threads, ubatch, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
