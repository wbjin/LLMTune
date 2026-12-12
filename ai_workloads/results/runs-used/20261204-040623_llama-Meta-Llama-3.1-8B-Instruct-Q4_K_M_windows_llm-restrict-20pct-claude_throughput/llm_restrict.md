# 20261204-040623_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-20pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 25.8 s (+0 s waiting on failed attempts, not counted); tokens: 26568 in, 2850 out (of which 1061 thinking); cost: $0.2695 (API list price; billed to the Claude subscription)
- history: <project>/LLMTune/ai_workloads/runs/20261204-040623_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-20pct-claude_throughput/trials.jsonl (25 evaluations of this run); profile: none
- system prompt: <project>/LLMTune/ai_workloads/prompts/my-prompt.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| n_gpu_layers | 99 | 99 | 8B Q4_K_M (~4.9GB, 33 layers) fits fully in 12GB VRAM; partial offload gave 15-18 t/s or timeouts vs 69 t/s full offload |
| no_kv_offload | False | False | KV cache on host halved tg (~36 vs ~69 t/s) in evals 6/13/22 |
| vk_prefer_host_memory | False | False | Discrete GPU; every run with it enabled (evals 12,14,23,24) timed out |
| device | Vulkan0 | Vulkan0 | Only device |
| repack | True | True | CPU-only weight layout; irrelevant with full GPU offload, keep default |
| cpu_tiled_mm | False | False | CPU matmul path unused with full GPU offload |
| cpu_disable_fusion | False | False | CPU-only; irrelevant with full GPU offload |
| vk_disable_mmvq | False | False | Avoid forbidden combo with force_mmvq; disabling MMVQ appeared to hurt tg (eval 22) |
| vk_force_mmvq | False | False | Avoid forbidden mutual-exclusion combo that wasted many evals; force_mmvq showed ~no gain (eval 15) |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| ubatch | 32..2048 (pow2) | 64..2048 | ubatch 32 slows prompt processing and risks timeout without helping tg |
| batch | 32..4096 (pow2) | 128..4096 | Tiny batches invite ubatch>batch violations and slow pp; no tg benefit |
| threads | 1..32 | 4..16 | Full GPU offload makes CPU threads minor; >16 physical cores adds SMT contention, very low counts add host overhead |
| load_mode | auto, none, mmap, mlock, mmap+mlock, dio | ['auto', 'none', 'mmap', 'dio'] | mlock crashed (GGML_ASSERT, eval 20); mlock variants need ulimit not available |

## Unchanged (full range): cpu_mask, cpu_strict, flash_attn, no_host, no_op_offload, poll, prio, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem
