#!/bin/bash
set -eu
set -o pipefail
P=$(cd "$(dirname "$0")" && pwd)
L=$(realpath "$1"); W=$(realpath "$2"); LOCK=$(realpath "$3")
cd "$W"
export LEAN_PATH="$PWD" LEAN_NUM_THREADS=1
for mod in CommonB CommonA Fixtures; do
 flock -w 180 "$LOCK" bash -c 'ulimit -v 8388608; exec timeout 180 "$@"' _ "$L" -j1 -s65536 -o "$mod.olean" "$mod.lean"
done
flock -w 180 "$LOCK" bash -c 'ulimit -v 8388608; exec timeout 180 "$@"' _ "$L" -j1 -s65536 Main.lean | python -B "$P/hash_records.py" > pins.txt
