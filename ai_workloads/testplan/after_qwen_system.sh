#!/bin/bash
# Follow-up to final_llama.sh (user request 2026-12-02): Qwen 0.8B with system knobs (--allow-system), throughput,
# 30 min each: plain, restrict 0% / 20% (claude), LLM search (claude); then their own analysis.
# Waits until the Llama queue has written "done". Timeout 35 s = 5x a normal Qwen evaluation (~7 s), as for Llama.
#   setsid nohup bash testplan/after_qwen_system.sh > /dev/null 2>&1 &        (from LLMTune/ai_workloads)
set -u
cd "$(dirname "$0")/.." && source testplan/common.sh && source ~/.venvs/cse592/bin/activate
source runs/final-llama.state
until grep -q "^done" runs/final-llama-$START.txt; do sleep 60; done
QSTART=$(date +%Y%m%d-%H%M)
IDX=runs/qwen-system-$QSTART.txt
Q="--platform $PLATFORM --model $HOME/models/Qwen3.5-0.8B-Q8_0.gguf --objective throughput --timeout 35 --budget-s 1800 --stop-after 3600 --allow-system"
run $IDX run_opentune_base.py $Q
run $IDX run_with_llm.py $Q --llm claude --warmup-frac 0
run $IDX run_with_llm.py $Q --llm claude --warmup-frac 0.2
run $IDX run_llm_search.py $Q --llm claude
python testplan/analyze.py --platform $PLATFORM --model Qwen3.5-0.8B-Q8_0 --since $QSTART \
  --out runs/analysis-$PLATFORM-Qwen3.5-0.8B-Q8_0-system >> $IDX 2>&1
echo "done $(date '+%F %H:%M')" >> $IDX
