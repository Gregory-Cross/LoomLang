#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
q="$PWD";here="$(dirname "$q")";lean="$here/q0416/toolchain/lean-4.8.0-linux/bin/lean"
(
 flock -w 600 9
 ulimit -v 8388608
 cd "$q/lean-src"
 export LEAN_PATH="$q/lean-out"
 "$lean" --version
 for f in BitDigits Product Division Counts Buffer BooleanSteps ShiftSteps ColumnCount DivCounted DivSizing Prices Faults420;do
  echo RUN "$f"
  timeout 120 "$lean" -o "$q/lean-out/$f.olean" "$f.lean"
 done
 timeout 120 "$lean" Axioms420.lean
 for f in WrongBool420 WrongShift420 WrongDiv420 WrongCount420;do
  echo EXPECTED_REJECTION "$f"
  rc=0;timeout 120 "$lean" "$f.lean" || rc=$?
  echo EXIT "$rc";test "$rc" = 1
 done
) 9>"$here/loom-workshop-r5/build.lock"
