# 20261203-181945_llama-Qwen3.5-4B-Q4_K_M_windows_llm-restrict-10pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 17.5 s (+0 s waiting on failed attempts, not counted); tokens: 12193 in, 1781 out (of which 766 thinking); cost: $0.1332 (API list price; billed to the Claude subscription)
- history: <project>/LLMTune/ai_workloads/runs/20261203-181945_llama-Qwen3.5-4B-Q4_K_M_windows_llm-restrict-10pct-claude_throughput/trials.jsonl (7 evaluations of this run); profile: none
- system prompt: <project>/LLMTune/ai_workloads/prompts/my-prompt.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| vk_prefer_host_memory | False | False | Discrete RX 6750 XT: forcing buffers into host memory moves weights/activations over PCIe; both timed-out trials had it enabled. |
| no_kv_offload | False | False | KV cache on host forces per-token PCIe traffic and CPU attention, clearly hurting tg on a dGPU with ample VRAM. |
| device | Vulkan0 | Vulkan0 | Only available device. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| n_gpu_layers | 0..99 | 36..99 | 4B Q4_K_M fits fully in 12 GB VRAM; partial offload pushes layers to CPU and sharply reduces tg (ngl=1 timed out). Values >= layer count are equivalent (67 ≈ 99). |

## Unchanged (full range): batch, cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, load_mode, no_host, no_op_offload, poll, prio, repack, threads, ubatch, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
