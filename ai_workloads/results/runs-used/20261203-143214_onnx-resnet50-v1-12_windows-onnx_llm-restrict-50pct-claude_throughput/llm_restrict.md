# 20261203-143214_onnx-resnet50-v1-12_windows-onnx_llm-restrict-50pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 12.1 s (+0 s waiting on failed attempts, not counted); tokens: 38767 in, 1208 out (of which 755 thinking); cost: $0.3216 (API list price; billed to the Claude subscription)
- history: <project>/LLMTune/ai_workloads/runs/20261203-143214_onnx-resnet50-v1-12_windows-onnx_llm-restrict-50pct-claude_throughput/trials.jsonl (45 evaluations of this run); profile: none
- system prompt: <project>/LLMTune/ai_workloads/prompts/my-prompt.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| ep | dml | dml | In earlier runs every CPU EP trial scored 0.05–0.27, while DirectML trials scored 0.7–1.36. ResNet50 at batch 1 runs much faster on the GPU here. |
| fix_batch_dim | False | True | Static shapes let DirectML compile the graph better. All top trials (about 1.32 to 1.36) used true, and the false trials scored lower. |
| io_binding | False | True | Binding inputs and outputs on the device skips a copy on every inference. The best trials (1.35–1.36) all used it; without it, an otherwise similar config dropped to about 1.01 (eval 42). |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| graph_opt | disable, basic, extended, all | ['extended', 'all'] | 'disable' scored 0.70–1.17 and 'basic' scored 1.19–1.23, while 'extended' and 'all' reached up to 1.36. Turning off graph optimization only adds overhead. |

## Unchanged (full range): allow_spinning, cpu_mem_arena, disable_prepacking, dml_disable_graph_fusion, dml_disable_metacommands, dml_perf_pref, dynamic_block_base, execution_mode, inter_op_threads, intra_op_threads, mem_pattern, prio
