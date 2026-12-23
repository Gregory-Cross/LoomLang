#!/bin/bash
set -u
cd "$(dirname "$0")/.."
root="$(cd .. && pwd)"
lean="$root/q0327/toolchain/lean-4.34.0-linux/bin/lean"
export LEAN_PATH="$PWD/olean"
export LEAN_NUM_THREADS=1
ulimit -v 8388608
cd lean-src
(flock -w 600 9; timeout 120 "$lean" -j1 -s131072 Math.lean) 9>"$root/loom-workshop-r5/build.lock"
echo MATH_EXIT:$?
(flock -w 600 9; timeout 120 "$lean" -j1 -s131072 -o "$LEAN_PATH/Shelf.olean" Shelf.lean) 9>"$root/loom-workshop-r5/build.lock"
echo SHELF_EXIT:$?
if test -f "$LEAN_PATH/Shelf.olean"; then
 for i in 0 1 6 7 50 51; do
  echo "Whole$i"
  (flock -w 600 9; timeout 120 "$lean" -j1 -s131072 "Whole$i.lean") 9>"$root/loom-workshop-r5/build.lock"
  echo EXIT:$?
 done
fi
