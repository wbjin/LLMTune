# 20261203-035254_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-20+50pct-claude_throughput (restrict call 2 of 2)

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 19.4 s (+0 s waiting on failed attempts, not counted); tokens: 45922 in, 2198 out (of which 872 thinking); cost: $0.3981 (API list price; billed to the Claude subscription)
- history: <project>/LLMTune/ai_workloads/runs/20261203-035254_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-20+50pct-claude_throughput/trials.jsonl (53 evaluations of this run); profile: none
- system prompt: <project>/LLMTune/ai_workloads/prompts/my-prompt.txt (exact text in request_2.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| n_gpu_layers | 99 | 99 | Partial offload (13-78 layers) caused timeouts; full GPU offload is required for good tg on a 12GB card that fits the 8B Q4 model. |
| device | Vulkan0 | Vulkan0 | Only available device. |
| no_kv_offload | False | False | KV cache on host halved tg_tps (35 vs 69). |
| vk_prefer_host_memory | False | False | Discrete GPU; host memory buffers are slow and every trial with it enabled that actually ran timed out. |
| vk_disable_fusion | False | False | Disabling fusion consistently cost ~4% tg (68.7 vs 71.7). |
| vk_disable_graph_optimize | False | False | Disabling graph optimize consistently cost ~2% tg (70.3 vs 71.7). |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| ubatch | 32..2048 (pow2) | 32..512 | Best tg seen with ubatch 64; larger ubatch (512/1024) gave lower tg. |
| batch | 32..4096 (pow2) | 64..4096 | Avoid the many wasted ubatch>batch constraint violations at batch=32. |
| threads | 1..32 | 4..32 | Full GPU offload makes threads minor; drop extreme low counts. |
| flash_attn | auto, on, off | ['auto', 'off'] | fa=on gave lower tg (64.7-68.1); off appears in all top configs. |

## Unchanged (full range): cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, load_mode, no_host, no_op_offload, poll, prio, repack, vk_disable_async, vk_disable_f16, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
