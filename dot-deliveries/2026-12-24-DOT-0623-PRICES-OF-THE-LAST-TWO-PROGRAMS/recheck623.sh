#!/bin/bash
set -euo pipefail
T=$1; BIN=$2; LOCK=$3
cd "$T"; export LEAN_PATH="$T/olean:$T" LEAN_NUM_THREADS=1 PATH="$BIN:$PATH"
flock -w180 "$LOCK" bash -c 'ulimit -v 8388608;time timeout 150s "$@"' _ "$BIN/leanchecker" CostRun623 NetPrice623 NetControls623 CountCompat623 SievePrice623 SievePrimePrice623 SieveGraph623
