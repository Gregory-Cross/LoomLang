#!/bin/bash
set -u
ROOT=$(pwd)
export LEAN_PATH=$ROOT/q0583/fresh-olean
LEAN=$ROOT/q0327/toolchain/lean-4.34.0-linux/bin/lean
run() { flock -w180 "$ROOT/loom-workshop-r5/build.lock" bash -c 'ulimit -v 8388608; time timeout 180s "$@"' _ "$LEAN" -j1 -s65536 "$@"; }
(cd q0583/patched/reference/lean/E3-shelf; run "$ROOT/q0583/AuditAvailable.lean") >q0583/audit-available.log 2>&1
echo "audit:$?"
run q0583/TransferControls.lean >q0583/transfer-controls-final.log 2>&1
echo "transfer:$?"
run q0583/RunControls.lean >q0583/run-controls-final.log 2>&1
echo "controls:$?"
# Four actual mathematical-definition mutations, without pins.
for n in 18 19 20 21; do
 run "q0583/fault-lean/$n.lean" >"q0583/fault-$n.log" 2>&1
 echo "fault-$n:$?"
done
