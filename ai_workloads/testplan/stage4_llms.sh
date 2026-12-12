#!/bin/bash
# Q5: Claude vs Gemini restrict quality, LLM calls only (no tuning, minutes). Takes a finished plain OpenTuner
# run as history, cuts it at 0 / 20 / 50 % of its tuning time, and asks each LLM to restrict at each point.
# Then scores every answer: share of known-bad settings removed, share of measured best configs kept.
#   bash testplan/stage4_llms.sh runs/<a plain opentune-base run folder> [prompt file]
set -u
PLAIN=${1:?usage: stage4_llms.sh <plain opentune-base run folder> [prompt]}; PROMPT=${2:-prompts/my-prompt.txt}
cd "$(dirname "$0")/.." && source testplan/common.sh && source ~/.venvs/cse592/bin/activate
D=runs/testplan-stage4-$(date +%Y%m%d-%H%M); mkdir -p $D; IDX=$D/index.txt
for f in 0 0.2 0.5; do
  python3 -c "
import json
rows = [json.loads(l) for l in open('$PLAIN/trials.jsonl') if l.strip()]
open('$D/history_$f.jsonl', 'w').writelines(json.dumps(r) + '\n' for r in rows if r['elapsed_s'] <= $f * $BUDGET)"
  for r in $(seq 1 $REPEATS); do for llm in claude gemini; do
    hist=(); [ "$f" != 0 ] && hist=(--history $D/history_$f.jsonl)
    run $IDX run_with_llm.py $COMMON --llm $llm --warmup-frac $f --prompt $PROMPT --space-only "${hist[@]}"
  done; done
done
python3 testplan/score_spaces.py $PLATFORM "$(basename $MODEL .gguf)" $IDX | tee $D/scores.md
