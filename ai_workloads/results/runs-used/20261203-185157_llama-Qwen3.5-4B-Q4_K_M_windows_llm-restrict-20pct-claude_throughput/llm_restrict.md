# 20261203-185157_llama-Qwen3.5-4B-Q4_K_M_windows_llm-restrict-20pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 18.9 s (+0 s waiting on failed attempts, not counted); tokens: 16791 in, 1896 out (of which 862 thinking); cost: $0.1590 (API list price; billed to the Claude subscription)
- history: <project>/LLMTune/ai_workloads/runs/20261203-185157_llama-Qwen3.5-4B-Q4_K_M_windows_llm-restrict-20pct-claude_throughput/trials.jsonl (13 evaluations of this run); profile: none
- system prompt: <project>/LLMTune/ai_workloads/prompts/my-prompt.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| n_gpu_layers | 99 | 99 | 4B Q4_K_M (~2.7GB) fits entirely in 12GB VRAM; partial offload forces CPU/PCIe work per token and hurts tg. |
| no_kv_offload | False | False | KV on host roughly halved tg_tps in evals 5 and 13 (~20 vs ~37.5 t/s). |
| vk_prefer_host_memory | False | False | Discrete GPU; host memory buffers kill bandwidth. Present in all timed-out runs. |
| vk_disable_f16 | False | False | RDNA2 has fast FP16; disabling only removes fast paths. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| load_mode | auto, none, mmap, mlock, mmap+mlock, dio | ['auto', 'none', 'mmap', 'mlock', 'mmap+mlock'] | dio appeared in every timeout (evals 2,7,8); load mode doesn't affect tg once loaded, so dio only adds timeout risk. |

## Unchanged (full range): batch, cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, device, flash_attn, no_host, no_op_offload, poll, prio, repack, threads, ubatch, vk_disable_async, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
