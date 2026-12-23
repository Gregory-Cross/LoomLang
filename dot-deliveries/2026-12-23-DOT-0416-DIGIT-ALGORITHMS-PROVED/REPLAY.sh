#!/usr/bin/env bash
set -euo pipefail
# Run from delivery directory; LEAN_BIN absolute path; WORK absolute empty scratch.
: "${LEAN_BIN:?set official Lean binary}" "${WORK:?set scratch output}" "${BUILD_LOCK:?set shared serial-build lock path}"
(
 flock -w 120 9
 ulimit -v 1048576
 export LEAN_PATH="$WORK"
 "$LEAN_BIN" --version
 for f in BitDigits Product Division Counts Buffer Faults; do
   echo "RUN $f"
   timeout 120 "$LEAN_BIN" -o "$WORK/$f.olean" "$f.lean"
 done
 echo "RUN Axioms"
 timeout 120 "$LEAN_BIN" Axioms.lean
 for f in WrongAnd WrongMul WrongStep; do
   echo "EXPECTED REJECTION $f"
   rc=0
   timeout 120 "$LEAN_BIN" "$f.lean" || rc=$?
   echo "EXIT $rc"
   test "$rc" = 1
 done
) 9>"$BUILD_LOCK"
