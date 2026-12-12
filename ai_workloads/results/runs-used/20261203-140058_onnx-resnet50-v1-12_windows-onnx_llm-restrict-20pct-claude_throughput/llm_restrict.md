# 20261203-140058_onnx-resnet50-v1-12_windows-onnx_llm-restrict-20pct-claude_throughput

**LLM RESTRICT: one LLM call pins knobs and narrows ranges (space.json, llm_restrict.md), then plain OpenTuner searches that reduced space.**

- objective: `throughput`; system knobs in the space: no
- LLM: claude, requested claude-opus-5-5 (effort high, via `claude -p`), answered by claude-opus-5-5
- LLM wall time: 18.4 s (+0 s waiting on failed attempts, not counted); tokens: 24766 in, 2022 out (of which 1013 thinking); cost: $0.2259 (API list price; billed to the Claude subscription)
- history: <project>/LLMTune/ai_workloads/runs/20261203-140058_onnx-resnet50-v1-12_windows-onnx_llm-restrict-20pct-claude_throughput/trials.jsonl (20 evaluations of this run); profile: none
- system prompt: <project>/LLMTune/ai_workloads/prompts/my-prompt.txt (exact text in request.json)

## Pinned

| knob | default | value | reason |
|---|---|---|---|
| ep | dml | dml | CPU EP measured 0.07-0.14x baseline vs ~1.32x for DirectML; never competitive. |
| fix_batch_dim | False | True | All ~1.32x configs used static batch dim; default (false) scored 1.0x. Static shapes help DML compile. |
| io_binding | False | False | io_binding with DML graph fusion enabled caused GPU device-removed crashes (evals 6, 18); no measurable gain when it worked (1.32x with or without). |
| execution_mode | sequential | sequential | DML EP requires/prefers sequential execution; parallel runs crashed or scored lower. |
| inter_op_threads | 0 | 0 | Only used in parallel execution mode, which is pinned off; irrelevant. |

## Narrowed

| knob | full domain | new | reason |
|---|---|---|---|
| graph_opt | disable, basic, extended, all | ['extended', 'all'] | disable (1.11x) and basic (~1.23x) clearly underperform 'all' (1.32x). |

## Unchanged (full range): allow_spinning, cpu_mem_arena, disable_prepacking, dml_disable_graph_fusion, dml_disable_metacommands, dml_perf_pref, dynamic_block_base, intra_op_threads, mem_pattern, prio
