# 20261203-055231_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-20pct-gemini_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: gemini, requested gemini-3.6-flash, answered by gemini-3.6-flash
- LLM wall time: 20.9 s (+912 s waiting on failed attempts, not counted); tokens: 13690 in, 1529 out (of which 1270 thinking); cost: $0.0000 (free tier)
- history: <project>/LLMTune/ai_workloads/runs/20261203-055231_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-20pct-gemini_throughput/trials.jsonl (17 evaluations of this run); profile: none
- system prompt: <project>/LLMTune/ai_workloads/prompts/my-prompt.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| device | Vulkan0 | Vulkan0 | Vulkan0 is the only available target device on this system. |
| no_kv_offload | False | False | Offloading KV cache to host RAM severely degrades token generation performance and frequently causes timeouts. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| n_gpu_layers | 0..99 | 32..99 | Llama-3.1 8B contains 32 layers. Offloading fewer than 32 layers forces CPU layer processing and degrades generation throughput. |
| threads | 1..32 | 4..32 | Fewer than 4 CPU worker threads choke prompt processing and tensor orchestration on host memory. |

## Unchanged (full range): batch, cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, load_mode, no_host, no_op_offload, poll, prio, repack, ubatch, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq, vk_prefer_host_memory
