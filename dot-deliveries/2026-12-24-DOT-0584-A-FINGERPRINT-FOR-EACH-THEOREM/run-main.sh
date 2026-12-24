#!/bin/bash
set -eu
set -o pipefail
P=$(cd "$(dirname "$0")" && pwd)
L=$(realpath "$1")
W=$(realpath "$2")
LOCK=$(realpath "$3")
ROOTS=$(realpath "$4")
ORDER=${5:-normal}
export LEAN_PATH="$W" LEAN_NUM_THREADS=1
if [ "$ORDER" = reverse ]; then
 printf 'import Shelf\nimport LoomE3\nimport Lean\n'
else
 printf 'import Lean\nimport LoomE3\nimport Shelf\n'
fi > "$W/FingerprintRun.lean"
tail -n +2 "$P/Fingerprint.lean" >> "$W/FingerprintRun.lean"
printf 'set_option maxRecDepth 100000\nset_option maxHeartbeats 0\nfingerprint\n' >> "$W/FingerprintRun.lean"
cat "$ROOTS" >> "$W/FingerprintRun.lean"
flock -w 180 "$LOCK" bash -c 'ulimit -v 8388608; exec timeout 240 "$@"' _ "$L" -j1 -s65536 "$W/FingerprintRun.lean" | python -B "$P/hash_records.py"
