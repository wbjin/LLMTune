# 20261130-062024_llama-Qwen3.5-0.8B-Q8_0_windows_llm-restrict-gemini_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: gemini, requested gemini-3.6-flash, answered by gemini-3.6-flash
- LLM wall time: 136.5 s; tokens: 4801 in, 2030 out (of which 1778 thinking); cost: $0.0000 (free tier)
- history: none; profile: none
- system prompt: runs/prompt-tests/prompts/my-prompt.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| device | Vulkan0 | Vulkan0 | Only available Vulkan device on host. |
| n_gpu_layers | 99 | 99 | The 0.8B model easily fits entirely inside 12GB GPU VRAM for maximum throughput. |
| no_kv_offload | False | False | Keeping KV cache on host causes severe PCIe bandwidth bottlenecks. |
| vk_prefer_host_memory | False | False | Host memory access is significantly slower than VRAM on a discrete RX 6750 XT GPU. |
| vk_disable_f16 | False | False | Disabling half-precision float support severely degrades GPU compute performance. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| threads | 1..32 | 2..16 | Host has 16 physical cores; fewer than 2 leads to starvation and >16 hyperthreads adds contention during host processing. |
| load_mode | auto, none, mmap, mlock, mmap+mlock, dio | ['auto', 'mmap', 'mlock'] | Prevents slow direct I/O and unmapped loading modes. |

## Unchanged (full range): batch, cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, no_host, no_op_offload, poll, prio, repack, ubatch, vk_disable_async, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
