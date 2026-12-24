#!/bin/bash
set -eu
ROOT=$PWD
OL=$ROOT/q0528/work/stage-olean-fresh
mkdir -p "$OL"; cp -aln "$ROOT/q0528/work/fresh-after/." "$OL/"
export LEAN_PATH=$OL
run(){ flock "$ROOT/loom-workshop-r5/build.lock" python -B "$ROOT/q0528/work/timed.py" "$ROOT/q0327/toolchain/lean-4.34.0-linux/bin/lean" -j1 -s131072 "$@"; }
for STAGE in stage1-0504 stage2-library; do
 echo "STAGE $STAGE"
 rm -f "$OL/LoomE3.olean" "$OL/Main.olean"
 run -o "$OL/LoomE3.olean" "$ROOT/q0528/work/$STAGE/LoomE3.lean"
 run -o "$OL/Main.olean" "$ROOT/q0528/work/$STAGE/Main.lean"
done
