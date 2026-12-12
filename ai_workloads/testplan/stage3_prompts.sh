#!/bin/bash
# Q4: prompt comparison (p0-current, p2-disasters, my-prompt) on the best single restrict % and the best
# multi-restrict schedule from stages 1-2. Plain OpenTuner (no prompt) is the reference from stage 1.
#   bash testplan/stage3_prompts.sh 0.2 0.2,0.5     (best single, best multi; ~REPEATS x 6 x 33 min)
set -u
SINGLE=${1:?usage: stage3_prompts.sh <best single fraction> <best multi schedule>}; MULTI=${2:?}
cd "$(dirname "$0")/.." && source testplan/common.sh && source ~/.venvs/cse592/bin/activate
IDX=runs/testplan-stage3-$(date +%Y%m%d-%H%M).txt
for r in $(seq 1 $REPEATS); do
  echo "--- round $r" >> $IDX
  for prompt in prompts/p0-current.txt prompts/p2-disasters.txt prompts/my-prompt.txt; do
    for f in $SINGLE $MULTI; do run $IDX run_with_llm.py $COMMON --llm $LLM --warmup-frac $f --prompt $prompt; done
  done
done
echo "done $(date '+%F %H:%M')" >> $IDX
