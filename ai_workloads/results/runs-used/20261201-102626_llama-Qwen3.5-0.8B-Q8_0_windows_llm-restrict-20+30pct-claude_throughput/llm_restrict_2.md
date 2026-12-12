# 20261201-102626_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20+30pct-claude_throughput (restrict call 2 of 2)

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 19.3 s (+0 s waiting on failed attempts, not counted); tokens: 44836 in, 2022 out (of which 1036 thinking); cost: $0.3859 (API list price; billed to the Claude subscription)
- history: <project>/LLMTune/ai_workloads/runs/20261201-102626_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20+30pct-claude_throughput/trials.jsonl (51 evaluations of this run); profile: none
- system prompt: <project>/LLMTune/ai_workloads/prompts/my-prompt.txt (exact text in request_2.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| vk_disable_host_visible_vidmem | False | True | Every run over 170 tokens/s had this on; with it off, comparable full-GPU settings stayed at or below about 97 tokens/s (baseline is about 96). |
| vk_prefer_host_memory | False | False | On this discrete GPU, preferring host memory dropped speed to about 14-17 tokens/s (evals 21, 32, 33). |
| no_kv_offload | False | False | Keeping the KV cache on the host dropped speed to about 31 tokens/s (evals 6, 8). |
| n_gpu_layers | 99 | 99 | A 0.8B model easily fits in 12 GB of VRAM. Every partial-offload run was much slower (17-91 tokens/s, against ~200 for the best full-offload runs). |
| device | Vulkan0 | Vulkan0 | This is the only device available. |
| repack | True | True | Only affects CPU weight layout. With all layers on the GPU it should have no effect, so it stays at the default. |
| cpu_tiled_mm | False | False | Only affects CPU matrix multiplication. With all layers on the GPU it should have no effect. |
| cpu_disable_fusion | False | False | Only affects CPU operation fusion. With all layers on the GPU it should have no effect. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|

## Unchanged (full range): batch, cpu_mask, cpu_strict, flash_attn, load_mode, no_host, no_op_offload, poll, prio, threads, ubatch, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_mmvq, vk_force_mmvq
