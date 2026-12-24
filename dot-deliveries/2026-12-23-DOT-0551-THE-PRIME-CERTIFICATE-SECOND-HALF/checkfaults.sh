#!/bin/bash
set -euo pipefail
ROOT=$(cd ..; pwd)
mkdir -p work/mutants/cache
for j in 0 1 2 3 4; do
 case $j in 0|1) f=PrimeReject;; 2) f=RowsBase;; 3|4) f=RowsReject;; esac
 export LEAN_PATH="$PWD/work/mutants/cache:$ROOT/q0528/work/fresh-after"
 # separate natural module boundaries
 for pair in "work/mutants/PrimeProgram$j.lean PrimeProgram" "delivery/SourcePath.lean SourcePath"; do
  read -r src dst <<<"$pair"
  flock -w180 "$ROOT/loom-workshop-r5/build.lock" bash -c 'ulimit -v 8388608; python -B delivery/measure.py timeout 120s "$@"' _ "$ROOT/q0327/toolchain/lean-4.34.0-linux/bin/lean" -j1 -s131072 -o "work/mutants/cache/$dst.olean" "$src" > "work/mutants/build-$j-$dst.log" 2>&1
 done
 set +e
 flock -w180 "$ROOT/loom-workshop-r5/build.lock" bash -c 'ulimit -v 8388608; python -B delivery/measure.py timeout 120s "$@"' _ "$ROOT/q0327/toolchain/lean-4.34.0-linux/bin/lean" -j1 -s131072 "delivery/$f.lean" > "work/mutants/fault-$j.log" 2>&1
 code=$?
 set -e
 echo "$j $f $code"
done
