#!/bin/bash
set -euo pipefail
T=$1; LEANBIN=$2; LOCK=$3; shift 3
export LEAN_PATH="$T/olean:$T"
export LEAN_NUM_THREADS=1
cd "$T"
for mod in "$@"; do
 flock -w180 "$LOCK" bash -c 'ulimit -v 8388608; time timeout 150s "$@"' _ "$LEANBIN/lean" -j1 -s65536 -o "$mod.olean" "$mod.lean"
done
