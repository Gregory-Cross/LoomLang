#!/bin/bash
set -euo pipefail
: "${LEAN_BIN:?Lean 4.34}" "${WORK:?scratch path}" "${BUILD_LOCK:?shared lock}"
(
 flock -w 420 9
 ulimit -v 8388608
 ulimit -f 131072
 export LEAN_NUM_THREADS=1
 export LEAN_PATH="$WORK"
 cd "$WORK"
 "$LEAN_BIN" --version
 # Only transitive imports of new module; not entire E3 audit.
 for f in LoomE3/Value LoomE3/Program LoomE3/Price LoomE3/Run LoomE3/Total LoomE3/Names/Named LoomE3/Names/Run SchedulePrice E4Core; do
   echo "COMPILE $f"
   timeout 300 "$LEAN_BIN" -j1 -s131072 -o "$f.olean" "$f.lean"
 done
) 9<>"$BUILD_LOCK"
