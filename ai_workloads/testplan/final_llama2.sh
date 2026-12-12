#!/bin/bash
# Llama 3.1 8B, 30 min each, no system knobs (2026-12-02 afternoon, after the 3 freezes): plain, restrict 0%+20%,
# restrict 20%+50%, restrict 0% (claude). After every run: analysis of all final runs since 04:28, then wait until
# Nextcloud has uploaded the run folder and the analysis, so a freeze loses nothing that finished.
# A run is skipped if it could not end before STOP_AT.
#   setsid nohup bash testplan/final_llama2.sh > /dev/null 2>&1 &        (from LLMTune/ai_workloads)
set -u
STOP_AT=${STOP_AT:-"16:15"}
cd "$(dirname "$0")/.." && source testplan/common.sh && source ~/.venvs/cse592/bin/activate
IDX=runs/final-llama2-$(date +%Y%m%d-%H%M).txt
STEM=$(basename $MODEL .gguf)
OUT=runs/analysis-$PLATFORM-$STEM
go() {
  if [ $(( $(date -d "$STOP_AT" +%s) - $(date +%s) )) -lt $(( (BUDGET / 60 + 4) * 60 )) ]; then
    echo "$(date '+%F %H:%M') skipped (would end after $STOP_AT): $*" >> $IDX; return
  fi
  run $IDX "$@"
  python testplan/analyze.py --platform $PLATFORM --model $STEM --since 20261202-0428 > /dev/null 2>&1
  python ../../tools/wait_synced.py "$(ls -dt runs/2026*_linux-desktop_* | head -1)" $OUT --timeout 600 >> $IDX 2>&1
}
go run_opentune_base.py $COMMON
go run_with_llm.py $COMMON --llm claude --warmup-frac 0,0.2
go run_with_llm.py $COMMON --llm claude --warmup-frac 0.2,0.5
go run_with_llm.py $COMMON --llm claude --warmup-frac 0
echo "done $(date '+%F %H:%M')" >> $IDX
