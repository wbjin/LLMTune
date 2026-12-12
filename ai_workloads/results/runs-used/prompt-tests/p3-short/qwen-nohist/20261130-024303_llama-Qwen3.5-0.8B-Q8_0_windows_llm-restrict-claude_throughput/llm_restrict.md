# 20261130-024303_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 17.5 s; tokens: 7004 in, 1577 out (of which 736 thinking); cost: $0.0779 (API list price; billed to the Claude subscription)
- history: none; profile: none
- system prompt: runs/prompt-tests/prompts/p3-short.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| n_gpu_layers | 99 | 99 | Tiny 0.8B Q8 model fits easily in 12 GB VRAM; full offload is clearly fastest for tg on a discrete RX 6750 XT, and partial offload only adds CPU compute and transfers. |
| batch | 2048 | 2048 | Logical batch size only affects prompt processing; objective is tg_tps only. |
| ubatch | 512 | 512 | Micro-batch size only affects prompt processing; tg uses 1-token batches. |
| no_kv_offload | False | False | Keeping the KV cache on the host forces attention onto the CPU or across PCIe for every token, which strictly hurts tg on a discrete GPU. |
| vk_prefer_host_memory | False | False | Discrete GPU: host memory buffers mean PCIe-bandwidth weight reads, which is far slower than VRAM for tg. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| cpu_mask | 0x0, 0x5555, 0xFFFF, 0x55555555, 0xFFFFFFFF | ['0x0', '0xFFFF', '0xFFFFFFFF'] | Dropped the one-thread-per-core masks 0x5555 and 0x55555555. Their bit pattern assumes SMT siblings are 2n/2n+1, but Windows numbers logical processors differently, so these masks are unreliable. CPU work is negligible with full GPU offload anyway. |
| prio | 0, 1, 2 | ['0', '2'] | Medium priority sits between normal and high and is unlikely to be uniquely best; 0 and 2 cover the range. |

## Unchanged (full range): cpu_disable_fusion, cpu_strict, cpu_tiled_mm, device, flash_attn, load_mode, no_host, no_op_offload, poll, repack, threads, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
