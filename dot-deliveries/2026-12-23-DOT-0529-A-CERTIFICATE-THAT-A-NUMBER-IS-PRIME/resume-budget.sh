#!/usr/bin/env bash
# Resume frozen ordered panel, shared lock only, no reacceptance or repeated completed keys.
set -u
cd "$(dirname "$0")/../.."
ulimit -v 4194304
M=$(echo q0529/inputs/dot-deliveries/*0521*/model-revised/blind.mjs)
start=$(date -u -d "$(cat q0529/delivery/START.utc)" +%s)
deadline=$((start+2700))
echo "TOTAL WALL BUDGET (from pre-run freeze, including lock wait): $(date -u -d "@$start" +%FT%TZ) .. $(date -u -d "@$deadline" +%FT%TZ)"
while true; do
  now=$(date -u +%s);remaining=$((deadline-now))
  if ((remaining<=0)); then echo "TOTAL BUDGET REACHED $(date -u +%FT%TZ)"; exit 124; fi
  echo "RESUME $(date -u +%FT%TZ) remaining_s=$remaining"
  timeout --kill-after=10s "${remaining}s" python -B q0529/delivery/run-panel.py --model "$M" --reference q0521/build-ref/evaluator --groups mutant,mutant-control,wrong,edge,large,carmichael,prime,composite --time 30 --large-time 180 --lock-time 90
  rc=$?
  echo "SESSION EXIT rc=$rc at $(date -u +%FT%TZ)"
  case "$rc" in
    0) echo "PANEL COMPLETE"; exit 0;;
    75) sleep 10;;
    124|137) echo "TOTAL BUDGET/HARD TIME CAP; no unlogged in-flight case counted"; exit "$rc";;
    *) echo "UNEXPECTED EXIT; hard stop, inspect ledger"; exit "$rc";;
  esac
done
