# 20261121-162632_llama-Meta-Llama-3.1-8B-Instruct-Q4_K_M_windows_llm-restrict-gemini_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: gemini, requested gemini-3.6-flash, answered by gemini-3.6-flash
- LLM wall time: 14.5 s; tokens: 4579 in, 2572 out (of which 2135 thinking); cost: $0.0000 (free tier)
- history: none; profile: none
- system prompt: runs/prompt-tests/prompts/p2-disasters.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| device | Vulkan0 | Vulkan0 | Only Vulkan0 device is available on this system. |
| no_kv_offload | False | False | Offloading KV cache to host memory creates severe PCIe overhead during token generation. |
| vk_prefer_host_memory | False | False | RX 6750 XT has 12GB of fast GDDR6 VRAM; using host memory drops throughput drastically. |
| no_op_offload | False | False | Disabling GPU op offloading forces execution back to host CPU, hurting overall throughput. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| n_gpu_layers | 0..99 | 32..99 | The 8B model fits completely in VRAM; offloading fewer than 32 layers severely degrades performance. |
| threads | 1..32 | 2..16 | Restrict worker threads to physical core count (16) to avoid SMT synchronization overhead. |
| load_mode | auto, none, mmap, mlock, mmap+mlock, dio | ['auto', 'mmap', 'none'] | Avoid memory locking (mlock) and direct IO (dio) which can fail or perform inconsistently in WSL2/Windows environments. |

## Unchanged (full range): batch, cpu_disable_fusion, cpu_mask, cpu_strict, cpu_tiled_mm, flash_attn, no_host, poll, prio, repack, ubatch, vk_disable_async, vk_disable_f16, vk_disable_fusion, vk_disable_graph_optimize, vk_disable_host_visible_vidmem, vk_disable_mmvq, vk_force_mmvq
