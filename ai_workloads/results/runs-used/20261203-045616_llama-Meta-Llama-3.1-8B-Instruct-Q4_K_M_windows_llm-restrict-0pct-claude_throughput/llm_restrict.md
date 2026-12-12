# 20261203-045616_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-0pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 19.5 s (+0 s waiting on failed attempts, not counted); tokens: 7104 in, 2140 out (of which 1187 thinking); cost: $0.0912 (API list price; billed to the Claude subscription)
- history: none (0 evaluations of this run); profile: none
- system prompt: prompts/p2-disasters.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| vk_prefer_host_memory | False | False | Discrete RX 6750 XT: placing buffers in host memory forces weight reads over PCIe, collapsing tg throughput. |
| no_kv_offload | False | False | KV on host moves attention to CPU with per-layer GPU<->CPU sync each token; expected large tg drop. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| n_gpu_layers | 0..99 | 28..33 | Llama-3.1-8B has 32 layers + output (33 = full offload, same as 99). Model fits in 12GB VRAM; leaving more than ~5 layers on CPU (DDR4 ~6x slower) would likely halve tg and risk the timeout. |

## Unchanged (full range): batch, cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, device, flash_attn, load_mode, no_host, no_op_offload, poll, prio, repack, threads, ubatch, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
