#!/bin/bash
# Stage 2 (~11.5 h at REPEATS=3): finish the Q3 sweep (10/40/50% get their remaining repeats) and Q3.5
# (restricting more than once; reference: restrict at 20% from stage 1).
# Argument: the best single restrict fraction from stage 1 (for "every 10% from the best %"), e.g. 0.2.
#   bash testplan/stage2_sweep_multi.sh 0.2      (from LLMTune/ai_workloads)
set -u
BEST=${1:?usage: stage2_sweep_multi.sh <best single restrict fraction from stage 1, e.g. 0.2>}
cd "$(dirname "$0")/.." && source testplan/common.sh && source ~/.venvs/cse592/bin/activate
IDX=runs/testplan-stage2-$(date +%Y%m%d-%H%M).txt
FROM_BEST=$(python3 -c "b=round(float('$BEST')*10); print(','.join(str(i/10) for i in range(b, 10)))")
for r in $(seq 1 $REPEATS); do
  echo "--- round $r" >> $IDX
  for f in 0.2,0.5 0.2,0.4,0.6 0.2,0.4,0.6,0.8 0,0.1,0.2,0.3,0.4,0.5,0.6,0.7,0.8,0.9 $FROM_BEST; do
    run $IDX run_with_llm.py $COMMON --llm $LLM --warmup-frac $f
  done
  [ $r -lt $REPEATS ] && for f in 0.1 0.4 0.5; do run $IDX run_with_llm.py $COMMON --llm $LLM --warmup-frac $f; done
done
echo "done $(date '+%F %H:%M')" >> $IDX
