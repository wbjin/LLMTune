# 20261202-053109_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_linux-desktop_llm-restrict-20pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 10.4 s (+0 s waiting on failed attempts, not counted); tokens: 24004 in, 1067 out (of which 571 thinking); cost: $0.2003 (API list price; billed to the Claude subscription)
- history: /home/USER/cloud/School/CSE592/final_project/LLMTune/ai_workloads/runs/20261202-053109_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_linux-desktop_llm-restrict-20pct-claude_throughput/trials.jsonl (26 evaluations of this run); profile: none
- system prompt: /home/USER/cloud/School/CSE592/final_project/LLMTune/ai_workloads/prompts/my-prompt.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| n_gpu_layers | 99 | 99 | The 8B Q4_K_M model (~4.9 GB, 33 offloadable layers) fits easily in the 12 GB RX 6750 XT. Partial offload (ngl 1–20) caused timeouts in earlier runs, and every value of 33 or more means full offload, so they all behave the same. |
| no_kv_offload | False | False | Keeping the KV cache on the host cut token-generation speed to about 0.53–0.55x of baseline in earlier runs. |
| device | Vulkan0 | Vulkan0 | This is the only GPU device available. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| batch | 32..4096 (pow2) | 256..4096 | Very small batch sizes mostly create invalid configs where ubatch is larger than batch, wasting evaluations. They also bring no gain for token generation when the whole model runs on the GPU. |
| ubatch | 32..2048 (pow2) | 128..2048 | ubatch=32 lowered token-generation speed (0.948x) and halved prompt-processing speed. Tiny micro-batches are never optimal. |

## Unchanged (full range): cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, load_mode, no_host, no_op_offload, poll, repack, threads, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
