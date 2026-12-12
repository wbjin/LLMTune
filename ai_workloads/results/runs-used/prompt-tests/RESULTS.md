# Prompt tests (space-only, 2026-11-21)

Prompts: runs/prompt-tests/prompts/. One call per cell. Scored against measured data (scorer: score_prompts.py here, run from ai_workloads with PYTHONPATH=.):
-log10 = search-space reduction (powers of 10); disasters = removed of {no_kv_offload=true, vk_prefer_host_memory=true, partial GPU offload};
winners = measured best configs (all earlier windows throughput runs of that model) still reachable; full-offload n_gpu_layers values count as equivalent.

```
prompt         context       llm     -log10 disasters  winners  blocked by
p0-current     llama-nohist  claude     2.6      2/3    5/8  vk_force_mmvq(3)
p0-current     llama-nohist  gemini     0.0      0/3    8/8  
p0-current     llama-hist20  claude     0.8      3/3    8/8  
p0-current     llama-hist20  gemini     0.2      0/3    8/8  
p0-current     qwen-hist20   claude     0.7      2/3    6/6  
p0-current     qwen-hist20   gemini     0.4      0/3    2/6  ubatch(4)
p1-evidence    llama-nohist  claude     0.7      0/3    2/8  batch(6)
p1-evidence    llama-nohist  gemini     0.0      0/3    8/8  
p1-evidence    llama-hist20  claude     2.3      2/3    8/8  
p1-evidence    llama-hist20  gemini     0.2      0/3    8/8  
p1-evidence    qwen-hist20   claude     1.1      3/3    4/6  vk_disable_host_visible_vidmem(2)
p1-evidence    qwen-hist20   gemini     1.9      3/3    0/6  vk_disable_f16(6), no_op_offload(4)
p2-disasters   llama-nohist  claude     2.8      3/3    6/8  load_mode(2)
p2-disasters   llama-nohist  gemini     1.7      2/3    4/8  no_op_offload(3), load_mode(2), threads(2)
p2-disasters   llama-hist20  claude     1.2      3/3    6/8  ubatch(2)
p2-disasters   llama-hist20  gemini     1.4      2/3    4/8  no_op_offload(3), vk_disable_f16(3)
p2-disasters   qwen-hist20   claude     2.6      3/3    6/6  
p2-disasters   qwen-hist20   gemini     2.0      3/3    1/6  ubatch(4), no_op_offload(4), batch(4)
p3-short       llama-nohist  claude     2.6      3/3    8/8  
p3-short       llama-nohist  gemini     3.5      3/3    5/8  no_op_offload(3)
p3-short       llama-hist20  claude     0.8      3/3    8/8  
p3-short       llama-hist20  gemini     1.4      2/3    4/8  no_op_offload(3), vk_disable_f16(3)
p3-short       qwen-hist20   claude     2.9      2/3    0/6  vk_prefer_host_memory(6), vk_disable_host_visible_vidmem(2)
p3-short       qwen-hist20   gemini     2.3      2/3    0/6  vk_disable_f16(6), batch(5), load_mode(5), ubatch(4), no_op_offload(4)
my-prompt      llama-nohist  claude     2.8      3/3    6/8  load_mode(2)
my-prompt      llama-nohist  gemini     3.2      3/3    4/8  no_op_offload(3), threads(2)
my-prompt      llama-hist20  claude     0.8      3/3    8/8  
my-prompt      llama-hist20  gemini     0.8      2/3    8/8  
my-prompt      qwen-hist20   claude     3.2      3/3    1/6  batch(4), vk_disable_host_visible_vidmem(2)
my-prompt      qwen-hist20   gemini     2.4      3/3    0/6  vk_disable_f16(6), ubatch(4), no_op_offload(4), batch(4)
```

### no history (Llama)

| prompt | Claude disasters | Claude winners | Claude cut | Gemini disasters | Gemini winners | Gemini cut |
|---|---|---|---|---|---|---|
| p0-current | 2/3 | 5/8 | 10^2.6 | 0/3 | 8/8 | 10^0.0 |
| p1-evidence | 0/3 | 2/8 | 10^0.7 | 0/3 | 8/8 | 10^0.0 |
| p2-disasters | 3/3 | 6/8 | 10^2.8 | 2/3 | 4/8 | 10^1.7 |
| p3-short | 3/3 | 8/8 | 10^2.6 | 3/3 | 5/8 | 10^3.5 |
| my-prompt | 3/3 | 6/8 | 10^2.8 | 3/3 | 4/8 | 10^3.2 |

### with history (Llama+Qwen)

| prompt | Claude disasters | Claude winners | Claude cut | Gemini disasters | Gemini winners | Gemini cut |
|---|---|---|---|---|---|---|
| p0-current | 5/6 | 14/14 | 10^0.8 | 0/6 | 10/14 | 10^0.3 |
| p1-evidence | 5/6 | 12/14 | 10^1.7 | 3/6 | 8/14 | 10^1.1 |
| p2-disasters | 6/6 | 12/14 | 10^1.9 | 5/6 | 5/14 | 10^1.7 |
| p3-short | 5/6 | 8/14 | 10^1.9 | 4/6 | 4/14 | 10^1.8 |
| my-prompt | 6/6 | 9/14 | 10^2.0 | 5/6 | 8/14 | 10^1.6 |
