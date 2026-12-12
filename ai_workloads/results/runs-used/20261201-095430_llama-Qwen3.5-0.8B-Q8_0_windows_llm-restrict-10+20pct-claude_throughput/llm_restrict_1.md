# 20261201-095430_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-10+20pct-claude_throughput (restrict call 1 of 2)

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 14.2 s (+0 s waiting on failed attempts, not counted); tokens: 14024 in, 1347 out (of which 751 thinking); cost: $0.1391 (API list price; billed to the Claude subscription)
- history: <project>/LLMTune/ai_workloads/runs/20261201-095430_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-10+20pct-claude_throughput/trials.jsonl (10 evaluations of this run); profile: none
- system prompt: <project>/LLMTune/ai_workloads/prompts/my-prompt.txt (exact text in request_1.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| vk_prefer_host_memory | False | False | Discrete RX 6750 XT: putting weights/buffers in host memory cut tg from ~96 to ~14.6 t/s (score ~0.15) in evals 8 and 9. |
| n_gpu_layers | 99 | 99 | The 0.8B Q8 model easily fits in 12 GB of VRAM. Partial offload sends layers to the CPU over PCIe and makes tg much slower (eval 10 with ngl=19 scored 0.115). |
| no_kv_offload | False | False | Keeping the KV cache on the host on a discrete GPU forces transfers over PCIe on every token, which slows token generation. |
| device | Vulkan0 | Vulkan0 | This is the only device available. |
| vk_disable_f16 | False | False | RDNA2 has fast FP16. Turning it off forces slower FP32 shader paths and gives no benefit. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| threads | 1..32 | 2..32 | Almost all work runs on the GPU, but a single thread could slow down host-side graph scheduling and ops. Every other thread count is still searched. |
| load_mode | auto, none, mmap, mlock, mmap+mlock, dio | ['auto', 'none', 'mmap', 'dio'] | The mlock modes can fail from the lock limit or privileges and don't help tg once weights are in VRAM. |

## Unchanged (full range): batch, cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, no_host, no_op_offload, poll, prio, repack, ubatch, vk_disable_async, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
