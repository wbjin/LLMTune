# 20261203-132946_onnx-resnet50-v1-12_windows-onnx_llm-restrict-0pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 16.3 s (+0 s waiting on failed attempts, not counted); tokens: 5897 in, 1770 out (of which 719 thinking); cost: $0.0826 (API list price; billed to the Claude subscription)
- history: none (0 evaluations of this run); profile: none
- system prompt: <project>/LLMTune/ai_workloads/prompts/my-prompt.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| disable_prepacking | False | False | Prepacking constant weights is a clear win for CPU conv/GEMM kernels on ResNet-50; disabling it only hurts (no effect on DML). |
| dml_disable_metacommands | False | False | Metacommands provide vendor-optimized convolution kernels; ResNet-50 is conv-dominated so disabling them severely degrades DML throughput. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| intra_op_threads | 0..32 | 4..32 | 1-3 threads would starve compute-bound CPU conv kernels on a 16C/32T Ryzen; default (0 -> 16 physical cores) is still covered by the range. |
| graph_opt | disable, basic, extended, all | ['basic', 'extended', 'all'] | Disabling graph optimization removes constant folding and Conv+BN fusion, clearly worse for ResNet-50 on either EP. |

## Unchanged (full range): allow_spinning, cpu_mem_arena, dml_disable_graph_fusion, dml_perf_pref, dynamic_block_base, ep, execution_mode, fix_batch_dim, inter_op_threads, io_binding, mem_pattern, prio
