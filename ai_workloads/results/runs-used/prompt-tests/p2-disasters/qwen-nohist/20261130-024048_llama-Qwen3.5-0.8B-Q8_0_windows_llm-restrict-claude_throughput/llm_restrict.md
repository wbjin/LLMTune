# 20261130-024048_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 13.5 s; tokens: 7096 in, 1171 out (of which 701 thinking); cost: $0.0698 (API list price; billed to the Claude subscription)
- history: none; profile: none
- system prompt: runs/prompt-tests/prompts/p2-disasters.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| n_gpu_layers | 99 | 99 | 0.8B model fits easily in 12 GB VRAM; any partial offload puts layers on CPU and adds per-token host round trips, which would likely cut TG throughput far below the full-GPU baseline. |
| no_kv_offload | False | False | Keeping the KV cache on the host forces attention onto the CPU and adds a GPU-CPU sync per layer per token, likely a large TG regression. |
| vk_prefer_host_memory | False | False | This is a discrete RX 6750 XT, not a UMA iGPU. Putting buffers in host memory means reading weights over PCIe, which would collapse TG speed. |
| device | Vulkan0 | Vulkan0 | This is the only device available. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| load_mode | auto, none, mmap, mlock, mmap+mlock, dio | ['auto', 'none', 'mmap'] | Native Windows llama.exe: mlock/dio may fail or misbehave, and load mode has no effect on TG speed once the weights are on the GPU. |

## Unchanged (full range): batch, cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, no_host, no_op_offload, poll, prio, repack, threads, ubatch, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
