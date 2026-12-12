# 20261202-231045_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-20pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 12.2 s (+0 s waiting on failed attempts, not counted); tokens: 16140 in, 1311 out (of which 644 thinking); cost: $0.1421 (API list price; billed to the Claude subscription)
- history: <project>/LLMTune/ai_workloads/runs/20261202-231045_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-20pct-claude_throughput/trials.jsonl (12 evaluations of this run); profile: none
- system prompt: <project>/LLMTune/ai_workloads/prompts/my-prompt.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| n_gpu_layers | 99 | 99 | The 8B Q4_K_M model (about 4.9 GB) fits entirely in the 12 GB of VRAM on the RX 6750 XT. Token generation is limited by memory bandwidth, so keeping any layers on the CPU makes it much slower. Every trial with partial offload timed out. |
| no_kv_offload | False | False | Keeping the KV cache in host memory means every token's attention step goes over PCIe, which badly hurts generation speed on a discrete GPU. Every trial with this setting turned on timed out. |
| vk_prefer_host_memory | False | False | This option only helps integrated GPUs that share system memory. On a discrete GPU it puts the buffers in system RAM, which is far slower. It was turned on in most of the trials that timed out. |
| vk_disable_f16 | False | False | RDNA2 supports fast f16, so turning it off forces slower f32 code paths. It was turned on in several trials that timed out and is not expected to help. |
| device | Vulkan0 | Vulkan0 | This is the only device available. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| ubatch | 32..2048 (pow2) | 128..2048 | Very small micro-batches make the 512-token prompt step much slower and raise the risk of hitting the 65 s timeout, without helping token generation. |
| batch | 32..4096 (pow2) | 128..4096 | Very small logical batches have the same prompt-step cost as small micro-batches. Raising the minimum also cuts down on invalid configs where ubatch is larger than batch. |

## Unchanged (full range): cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, load_mode, no_host, no_op_offload, poll, prio, repack, threads, vk_disable_async, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
