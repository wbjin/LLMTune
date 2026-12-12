# 20261130-023354_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 22.1 s; tokens: 21813 in, 2073 out (of which 898 thinking); cost: $0.2027 (API list price; billed to the Claude subscription)
- history: runs/20261121-045310_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-20iter-claude_throughput/warmup/trials.jsonl; profile: none
- system prompt: runs/prompt-tests/prompts/my-prompt.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| vk_disable_host_visible_vidmem | False | True | Full-offload runs with it on hit 178-204 tg_tps (~1.8-2.1x); with it off ~87-97 (<=1x). Clear big win. |
| no_kv_offload | False | False | KV cache on host dropped tg to ~35 tps (0.36x) every time. |
| vk_prefer_host_memory | False | False | Discrete 12GB GPU; host memory runs gave 10-14 tps (0.1-0.15x). |
| n_gpu_layers | 99 | 99 | 0.8B model fits easily in VRAM; partial offload (5, 51 layers) was 0.15-0.22x. All values >= layer count are equivalent. |
| device | Vulkan0 | Vulkan0 | Only available device. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| threads | 1..32 | 4..32 | Fully GPU-resident; threads mostly matter for dispatch, very low counts only risk slowdown. |

## Unchanged (full range): batch, cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, load_mode, no_host, no_op_offload, poll, prio, repack, ubatch, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_mmvq, vk_force_mmvq
