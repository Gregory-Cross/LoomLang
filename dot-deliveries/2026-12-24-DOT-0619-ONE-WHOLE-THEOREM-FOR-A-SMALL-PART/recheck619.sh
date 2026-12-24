#!/bin/bash
set -euo pipefail
T=$1; BIN=$2; LOCK=$3
export LEAN_PATH="$T/olean:$T" PATH="$BIN:$PATH" LEAN_NUM_THREADS=1
cd "$T"
flock -w180 "$LOCK" bash -c 'ulimit -v 8388608; time timeout 150s "$@"' _ "$BIN/leanchecker" Whole619 TextContract619 Controls619 Panel6190 Panel6191 Panel6192
