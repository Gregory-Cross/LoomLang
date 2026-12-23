#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../lean-src"
root="$(cd ../.. && pwd)"
export PATH="$root/q0327/toolchain/lean-4.34.0-linux/bin:$PATH"
export LEAN_NUM_THREADS=1
export LEAN_PATH="$PWD:$PWD/.lake/build/lib/lean"
ulimit -v 8388608
(
flock -w 900 9
timeout 120 lean Math.lean
timeout 120 lean -o Shelf.olean Shelf.lean
) 9>"$root/loom-workshop-r5/build.lock"
for i in 0 1 6 7 50 51; do
  echo "Whole$i"
  (flock -w 900 9; timeout 120 lean "Whole$i.lean") 9>"$root/loom-workshop-r5/build.lock" || echo "FAIL $i $?"
done
