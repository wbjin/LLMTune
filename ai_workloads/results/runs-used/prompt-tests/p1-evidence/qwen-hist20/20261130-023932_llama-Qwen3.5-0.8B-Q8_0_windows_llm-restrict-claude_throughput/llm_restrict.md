# 20261130-023932_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 23.9 s; tokens: 21510 in, 2397 out (of which 1146 thinking); cost: $0.2091 (API list price; billed to the Claude subscription)
- history: runs/20261121-045310_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20iter-claude_throughput/warmup/trials.jsonl; profile: none
- system prompt: runs/prompt-tests/prompts/p1-evidence.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| device | Vulkan0 | Vulkan0 | Only value in domain. |
| no_kv_offload | False | False | Every trial with nkvo=true collapsed tg (evals 10,18,20: 0.35/0.37/0.11; evals 3,6 also slow); eval 18 differs little from 1.8-2.1 configs. |
| vk_prefer_host_memory | False | False | All trials with it true had tg 10.7-14.4 (evals 6,11,20), incl. eval 11 with KV on GPU and full offload; discrete GPU. |
| vk_disable_host_visible_vidmem | False | True | All full-offload, KV-on-GPU runs with it true scored 1.83-2.09 (evals 7,9,12,17, incl. eval 9 with no_host=false); runs with it false scored 0.90-1.0 (baseline, eval 19). |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| n_gpu_layers | 0..99 | 24..99 | All good results (1.83-2.09) used ngl 87-99 (full offload of a small model). Low offload (ngl 5, eval 3) gave ~22 tok/s, though nkvo was also on there. Lower bound kept at the approximate layer count to leave some partial offload in. |

## Unchanged (full range): batch, cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, load_mode, no_host, no_op_offload, poll, prio, repack, threads, ubatch, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_mmvq, vk_force_mmvq
