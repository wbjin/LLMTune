#!/bin/bash
# Stage 1 (first night, ~8.5 h at REPEATS=3): the core comparison, ordered so results are usable early.
#   round 1: plain, restrict at 0%, restrict at 20%, LLM search      -> one of each after ~2.2 h
#   sweep preview: restrict at 10%, 40%, 50% (once each)             -> Q3 shape after ~3.9 h
#   rounds 2..REPEATS of the core four                               -> repeats for mean ± sd
#   bash testplan/stage1_core.sh          (from LLMTune/ai_workloads)
set -u
cd "$(dirname "$0")/.." && source testplan/common.sh && source ~/.venvs/cse592/bin/activate
IDX=runs/testplan-stage1-$(date +%Y%m%d-%H%M).txt
core() {
  run $IDX run_opentune_base.py $COMMON
  run $IDX run_with_llm.py $COMMON --llm $LLM --warmup-frac 0
  run $IDX run_with_llm.py $COMMON --llm $LLM --warmup-frac 0.2
  run $IDX run_llm_search.py $COMMON --llm $LLM
}
echo "--- core round 1" >> $IDX; core
echo "--- sweep preview" >> $IDX
for f in 0.1 0.4 0.5; do run $IDX run_with_llm.py $COMMON --llm $LLM --warmup-frac $f; done
for r in $(seq 2 $REPEATS); do echo "--- core round $r" >> $IDX; core; done
echo "done $(date '+%F %H:%M')" >> $IDX
