#!/bin/bash
set -eu
ROOT=$(pwd)
Q=$ROOT/q0587
LEAN=$ROOT/q0327/toolchain/lean-4.34.0-linux/bin/lean
for n in 3 4; do
  ST="$Q/fault-$n-stage"; mkdir -p "$ST/Shelf/Table"
  cp -al "$Q/olean" "$ST/olean"
  rm "$ST/olean/Shelf/Table/Raw.olean"
  cp "$Q/fault-lean/$n.lean" "$ST/Shelf/Table/Raw.lean"
  cp "$Q/work/Shelf/Table/Raw2.lean" "$ST/Shelf/Table/Raw2.lean"
  (
    cd "$ST"; export LEAN_PATH="$ST/olean"
    flock -w180 "$ROOT/loom-workshop-r5/build.lock" bash -c 'ulimit -v 8388608; time timeout 120s "$@"' _ "$LEAN" -j1 -s65536 -o "$ST/olean/Shelf/Table/Raw.olean" "$ST/Shelf/Table/Raw.lean"
    flock -w180 "$ROOT/loom-workshop-r5/build.lock" bash -c 'ulimit -v 8388608; time timeout 120s "$@"' _ "$LEAN" -j1 -s65536 "$ST/Shelf/Table/Raw2.lean" || echo "downstream exit:$?"
  ) >"$Q/fault-$n-downstream.log" 2>&1
done
