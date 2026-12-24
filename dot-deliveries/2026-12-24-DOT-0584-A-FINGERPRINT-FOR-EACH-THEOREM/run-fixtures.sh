#!/usr/bin/env bash
set -eu
set -o pipefail
P=$(cd "$(dirname "$0")" && pwd)
L=$(realpath "$1"); W=$(realpath "$2"); LOCK=$(realpath "$3")
for arm in base weak benign; do
 (
 cd "$W/$arm"
 export LEAN_PATH="$PWD" LEAN_NUM_THREADS=1
 for mod in CommonA CommonB Fixtures; do
  flock -w 180 "$LOCK" bash -c 'ulimit -v 8388608; exec timeout 180 "$@"' _ "$L" -j1 -s65536 -o "$mod.olean" "$mod.lean"
 done
 { echo 'import Fixtures'; cat "$P/Fingerprint.lean" | tail -n +2; echo 'set_option maxRecDepth 100000'; echo 'set_option maxHeartbeats 0'; printf 'fingerprint'; for n in {1..5}; do for j in {0..3}; do printf ' F%s%s.claim' "$n" "$j"; done; done; echo; } > Main.lean
 # import Lean before Fixtures as fingerprint code requires it
 sed -i '1i import Lean' Main.lean
 flock -w 180 "$LOCK" bash -c 'ulimit -v 8388608; exec timeout 180 "$@"' _ "$L" -j1 -s65536 Main.lean | python -B "$P/hash_records.py" > pins.txt
 )
done
