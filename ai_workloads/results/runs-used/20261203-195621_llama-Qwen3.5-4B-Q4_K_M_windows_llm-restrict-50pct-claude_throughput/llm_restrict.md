# 20261203-195621_llama-Qwen3.5-4B-Q4_K_M_windows_llm-restrict-50pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 20.0 s (+0 s waiting on failed attempts, not counted); tokens: 38592 in, 2108 out (of which 1078 thinking); cost: $0.3376 (API list price; billed to the Claude subscription)
- history: <project>/LLMTune/ai_workloads/runs/20261203-195621_llama-Qwen3.5-4B-Q4_K_M_windows_llm-restrict-50pct-claude_throughput/trials.jsonl (44 evaluations of this run); profile: none
- system prompt: <project>/LLMTune/ai_workloads/prompts/my-prompt.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| vk_disable_host_visible_vidmem | False | True | Every high-scoring trial (~80-82 tg t/s, score ~2.15-2.20) has this on; with it off, every run stays near the ~37.5 t/s baseline. |
| no_kv_offload | False | False | Keeping the KV cache on the host cut token generation to 15-18 t/s (score ~0.41-0.49) in trials 18, 21, 24 and 30. |
| vk_prefer_host_memory | False | False | This is a dedicated graphics card, not an integrated one that shares system memory. Trials 17 and 26-29 with this on all hit the 65 s timeout. |
| vk_force_mmvq | False | False | Many trials were wasted on the vk_disable_mmvq + vk_force_mmvq conflict. Forcing it gave no gain (77.9-80.8 t/s), and the best runs had disable_mmvq on, which stays searchable. |
| vk_disable_fusion | False | False | Turning off GPU op fusion lowered token generation (79.4 vs 82.3 t/s in an otherwise identical config) and has no expected upside. |
| device | Vulkan0 | Vulkan0 | Only one device. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| n_gpu_layers | 0..99 | 64..99 | All values here offload every layer of the 4B model; the earlier runs at 65 and 91 still hit ~81-82 t/s. Partial offload (9, 23) timed out or crashed. |
| threads | 1..32 | 2..16 | With the model fully on the GPU, the CPU threads mostly sit idle waiting. Going past 16 physical cores adds polling and SMT contention with no benefit; 11 and 16 threads scored the same. |
| batch | 32..4096 (pow2) | 512..4096 | Small batches only slow prompt processing and make ubatch > batch conflicts more likely; they don't help token generation. |
| ubatch | 32..2048 (pow2) | 256..2048 | Very small ubatch (32) cut prompt speed to ~280 t/s, which makes each trial longer, with no gain in token generation. |

## Unchanged (full range): cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, load_mode, no_host, no_op_offload, poll, prio, repack, vk_disable_async, vk_disable_f16, vk_disable_graph_optimize, vk_disable_mmvq
