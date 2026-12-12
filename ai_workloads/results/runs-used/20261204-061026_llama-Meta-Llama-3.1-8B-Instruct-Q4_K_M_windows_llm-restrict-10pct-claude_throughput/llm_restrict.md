# 20261204-061026_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-10pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 21.4 s (+0 s waiting on failed attempts, not counted); tokens: 17502 in, 2207 out (of which 1157 thinking); cost: $0.1709 (API list price; billed to the Claude subscription)
- history: <project>/LLMTune/ai_workloads/runs/20261204-061026_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-10pct-claude_throughput/trials.jsonl (14 evaluations of this run); profile: none
- system prompt: <project>/LLMTune/ai_workloads/prompts/my-prompt.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| vk_prefer_host_memory | False | False | Discrete RX 6750 XT: host-memory buffers force weights over PCIe; every timed-out trial had this enabled. |
| no_kv_offload | False | False | Keeping the KV cache on the host pushes attention to the CPU and adds PCIe traffic; 4 of 5 timeouts had this enabled. |
| n_gpu_layers | 99 | 99 | The 8B Q4_K_M model (~4.9 GB) fits fully in 12 GB VRAM. Partial offload makes generation CPU/memory-bound and caused timeouts; every value >=33 behaves the same. |
| device | Vulkan0 | Vulkan0 | Only one device is available. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| threads | 1..32 | 4..16 | With full GPU offload, CPU threads only drive the GPU. Very low counts or SMT oversubscription won't help, and extremes risk slowdowns. |
| ubatch | 32..2048 (pow2) | 128..2048 | Tiny micro-batches slow prompt processing a lot (wasting time per run toward the 65 s timeout) and can't improve token generation. |
| batch | 32..4096 (pow2) | 128..4096 | Matches the ubatch narrowing and cuts down on ubatch>batch constraint failures; batch size has little effect on generation. |

## Unchanged (full range): cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, load_mode, no_host, no_op_offload, poll, prio, repack, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
