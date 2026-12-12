#!/bin/bash
# Final runs, Llama 3.1 8B Q4_K_M on the native Linux desktop (2026-12-02), 30 min of tuning per run (~33 min with the
# in-run baseline). Ordered so that stopping at any point leaves usable answers:
#   block 1  core round 1: plain, restrict 0% / 20% (claude), LLM search (claude)              Q1, Q2
#   block 2  standalone LLM agent (method 1); system knobs: plain / restrict 0% with --allow-system;
#            restrict 0% with gemini                                                             Q-agent, Q-system, Q5
#   block 3  core round 2                                                                        repeats
#   block 4  restrict at 50%, at 20+50%, prompt p2-disasters at 0%, restrict 20% gemini         Q3, Q3.5, Q4, Q5
#   block 5  core round 3, then a 2nd plain with system knobs                                    repeats
#   at STOP_AT (or when block 5 is done): analysis -> runs/analysis-<platform>-<model>/RESULTS.md (30-min runs)
#   pause until RESUME_AT (16:45), then block 6, without a stop time: 1-hour runs (core methods + one-shot agent, 2 rounds), with
#            their own analysis (runs/analysis-<platform>-<model>-60min/) after every run
# A run in blocks 1-5 is skipped if it could not finish before STOP_AT (time left for the analysis).
#   setsid nohup bash testplan/final_llama.sh > /dev/null 2>&1 &        (from LLMTune/ai_workloads)
# After a reboot (system freeze 2026-12-02 03:48), `final_llama.sh resume` (crontab @reboot) continues the queue: finished
# steps are skipped, the run that was interrupted is added to testplan/exclude.txt. Only one copy runs at a time (flock).
set -u
STOP_AT=${STOP_AT:-"15:45"}
cd "$(dirname "$0")/.." && source testplan/common.sh && source ~/.venvs/cse592/bin/activate
exec 9> runs/.final-llama.flock; flock -n 9 || exit 0      # one queue at a time
STATE=runs/final-llama.state
if [ "${1:-}" = resume ]; then
  [ -f $STATE ] || exit 0
  source $STATE                                              # START of the queue being resumed
  IDX=runs/final-llama-$START.txt
  grep -q "^done" $IDX && exit 0
  echo "--- resumed after reboot $(date '+%F %H:%M')" >> $IDX
  if [ -f runs/final-llama-$START.current ] && ! grep -qx "$(cat runs/final-llama-$START.current)" runs/final-llama-$START.done; then
    d=$(ls -dt runs/2026*_linux-desktop_* | head -1)
    echo "$(basename $d | cut -c1-15) interrupted by a system freeze / reboot (queue $START)" >> testplan/exclude.txt
    echo "    interrupted run excluded: $(basename $d)" >> $IDX
  fi
else
  START=$(date +%Y%m%d-%H%M)
  echo "START=$START" > $STATE
  IDX=runs/final-llama-$START.txt
fi
DONE=runs/final-llama-$START.done; touch $DONE
STEP=0
todo() {   # next step; false if it already finished before a reboot
  STEP=$((STEP + 1))
  grep -qx $STEP $DONE && return 1
  echo $STEP > runs/final-llama-$START.current
}
STEM=$(basename $MODEL .gguf)
RUN_MIN=$(( BUDGET / 60 + 5 ))                  # tuning + baseline + margin
go() {   # run only if it can finish before STOP_AT
  todo || return 0
  if [ $(( $(date -d "$STOP_AT" +%s) - $(date +%s) )) -lt $(( RUN_MIN * 60 )) ]; then
    echo "$(date '+%F %H:%M') skipped (would end after $STOP_AT): $*" >> $IDX; echo $STEP >> $DONE; return
  fi
  run $IDX "$@"
  echo $STEP >> $DONE
}
core() {
  go run_opentune_base.py $COMMON
  go run_with_llm.py $COMMON --llm claude --warmup-frac 0
  go run_with_llm.py $COMMON --llm claude --warmup-frac 0.2
  go run_llm_search.py $COMMON --llm claude
}
echo "--- block 1: core round 1" >> $IDX; core
echo "--- block 2: agent, system knobs, gemini" >> $IDX
go run_llm_oneshot.py --platform $PLATFORM --model $MODEL --timeout 65 --budget-s $BUDGET
go run_opentune_base.py $COMMON --allow-system
go run_with_llm.py $COMMON --llm claude --warmup-frac 0 --allow-system
go run_with_llm.py $COMMON --llm gemini --warmup-frac 0
echo "--- block 3: core round 2" >> $IDX; core
echo "--- block 4: when / how often to restrict, prompt, gemini" >> $IDX
go run_with_llm.py $COMMON --llm claude --warmup-frac 0.5
go run_with_llm.py $COMMON --llm claude --warmup-frac 0.2,0.5
go run_with_llm.py $COMMON --llm claude --warmup-frac 0 --prompt prompts/p2-disasters.txt
go run_with_llm.py $COMMON --llm gemini --warmup-frac 0.2
echo "--- block 5: core round 3" >> $IDX; core
go run_opentune_base.py $COMMON --allow-system
if todo; then
  echo "--- analysis $(date '+%F %H:%M')" >> $IDX
  python testplan/analyze.py --platform $PLATFORM --model $STEM --since $START >> $IDX 2>&1
  echo $STEP >> $DONE
fi

# pause until RESUME_AT, so nothing runs while the user logs in and checks the results
RESUME_AT=${RESUME_AT:-"16:45"}
wait_s=$(( $(date -d "$RESUME_AT" +%s) - $(date +%s) ))
echo "--- pause until $RESUME_AT ($(( wait_s > 0 ? wait_s / 60 : 0 )) min)" >> $IDX
[ $wait_s -gt 0 ] && sleep $wait_s

# block 6: 1-hour runs, no stop time (kill the script to stop: pkill -f testplan/final_llama.sh; pkill -f "python run_";
# and remove the @reboot line from crontab -e, or it resumes after the next boot)
H="--platform $PLATFORM --model $MODEL --objective throughput --timeout 65 --budget-s 3600 --stop-after 7200"
long() {
  todo || return 0
  run $IDX "$@"
  echo $STEP >> $DONE
  python testplan/analyze.py --platform $PLATFORM --model $STEM --since $START --budget-s 3600 \
    --out runs/analysis-$PLATFORM-$STEM-60min > /dev/null 2>&1
}
for r in 1 2; do
  echo "--- block 6: 1-hour round $r" >> $IDX
  long run_opentune_base.py $H
  long run_with_llm.py $H --llm claude --warmup-frac 0
  long run_with_llm.py $H --llm claude --warmup-frac 0.2
  long run_llm_search.py $H --llm claude
  [ $r = 1 ] && long run_llm_oneshot.py --platform $PLATFORM --model $MODEL --timeout 65 --budget-s 3600
done
echo "done $(date '+%F %H:%M')" >> $IDX
