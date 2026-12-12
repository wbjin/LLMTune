# Shared settings for the test-plan stages. EDIT THESE THREE LINES on a new system (e.g. native Linux).
PLATFORM=linux-desktop                          # windows / wsl / linux-native / linux-desktop (params/<name>.toml)
MODEL=~/models/Meta-Llama-3.1-8B-Instruct-Q4_K_M.gguf   # final runs (2026-12-02); Qwen 0.8B for smoke tests only
REPEATS=3                       # runs per variant (each ~33 min: 30 min tuning + ~2 min baseline)

LLM=claude                      # restrict / search LLM for Q3, Q3.5, Q4 (Gemini free tier: ~1 search run per day)
BUDGET=1800                     # tuning seconds per run (baseline not included)
# --timeout 65 = 5x a normal Llama 8B evaluation (~13 s); user choice 2026-12-02. (OpenTuner own default: 2x the best time; the harness uses this fixed timeout instead)
# (the Windows pilot used 300 s; on Linux host-memory configs then cost 245-300 s each, measured 2026-12-02)
COMMON="--platform $PLATFORM --model $MODEL --objective throughput --timeout 65 --budget-s $BUDGET --stop-after $((BUDGET * 2))"

# Run one experiment. Its full output is in its own run folder (console.log); the stage index only records
# start / exit (and the last error lines if it failed).
run() {
  local idx=$1; shift
  echo "$(date '+%F %H:%M') start: $*" >> "$idx"
  local err; err=$(mktemp)
  python "$@" > /dev/null 2> "$err"; local rc=$?
  echo "$(date '+%F %H:%M') exit $rc" >> "$idx"
  [ $rc -ne 0 ] && tail -5 "$err" | sed 's/^/    /' >> "$idx"
  rm -f "$err"
}
