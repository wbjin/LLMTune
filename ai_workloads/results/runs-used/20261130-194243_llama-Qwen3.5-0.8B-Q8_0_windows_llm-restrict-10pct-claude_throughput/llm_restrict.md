# 20261130-194243_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-10pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 23.5 s (+0 s waiting on failed attempts, not counted); tokens: 12560 in, 2364 out (of which 675 thinking); cost: $0.1478 (API list price; billed to the Claude subscription)
- history: <project>/LLMTune/ai_workloads/runs/20261130-194243_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-10pct-claude_throughput/trials.jsonl (7 evaluations of this run); profile: none
- system prompt: <project>/LLMTune/ai_workloads/prompts/my-prompt.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| n_gpu_layers | 99 | 99 | Small 0.8B model fits easily in 12GB VRAM; partial offload (trials with ngl 5-24) gave 0.12-0.21x baseline. |
| device | Vulkan0 | Vulkan0 | Only option. |
| no_kv_offload | False | False | Keeping KV cache on host forces PCIe traffic per token on a discrete GPU; clearly harmful for TG. |
| vk_prefer_host_memory | False | False | Discrete GPU (not UMA); host-memory buffers severely reduce bandwidth for TG. |
| vk_disable_host_visible_vidmem | False | False | Default keeps buffers in VRAM; the setting is meant as a driver workaround and is not expected to speed up a discrete GPU. |
| vk_disable_f16 | False | False | RDNA2 supports fast f16; disabling forces slower fallback paths. |
| repack | True | True | CPU-only weight layout; irrelevant with full GPU offload, pin to default to shrink search. |
| cpu_tiled_mm | False | False | CPU matmul path unused with full GPU offload; pin to default. |
| cpu_disable_fusion | False | False | CPU fusion irrelevant with full GPU offload; pin to default. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| threads | 1..32 | 1..16 | GPU-resident model; CPU threads only dispatch work, SMT oversubscription beyond 16 physical cores adds overhead without benefit. |
| batch | 32..4096 (pow2) | 128..4096 | Tiny batches don't affect TG but make PP and each trial run very slow (wasted eval time). |
| ubatch | 32..2048 (pow2) | 128..2048 | ubatch 32-64 slowed PP 15-40x and inflated trial time; TG unaffected by larger values. |

## Unchanged (full range): cpu_mask, cpu_strict, flash_attn, load_mode, no_host, no_op_offload, poll, prio, vk_disable_async, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_mmvq, vk_force_mmvq
