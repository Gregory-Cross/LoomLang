#!/usr/bin/env bash
set -euo pipefail
: "${LEAN_BIN:?official Lean4 binary}" "${WORK:?scratch olean directory}" "${BUILD_LOCK:?shared slot}"
(
 flock -w 120 9
 ulimit -v 1048576
 export LEAN_PATH="$WORK"
 "$LEAN_BIN" --version
 for f in BitDigits Product Division Counts Buffer BooleanSteps ShiftSteps ColumnCount DivCounted DivSizing Prices Faults420; do
   echo "RUN $f"
   timeout 120 "$LEAN_BIN" -o "$WORK/$f.olean" "$f.lean"
 done
 echo "RUN Axioms420"
 timeout 120 "$LEAN_BIN" Axioms420.lean
 for f in WrongBool420 WrongShift420 WrongDiv420 WrongCount420; do
   echo "EXPECTED REJECTION $f"
   rc=0
   timeout 120 "$LEAN_BIN" "$f.lean" || rc=$?
   echo "EXIT $rc"
   test "$rc" = 1
 done
) 9>"$BUILD_LOCK"
