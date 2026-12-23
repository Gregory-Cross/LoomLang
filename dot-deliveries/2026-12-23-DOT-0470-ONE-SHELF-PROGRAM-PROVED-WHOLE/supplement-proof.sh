#!/bin/bash
set -u
cd "$(dirname "$0")/..";root="$(cd .. && pwd)"
lean="$root/q0327/toolchain/lean-4.34.0-linux/bin/lean"
export LEAN_PATH="$PWD/olean"
export LEAN_NUM_THREADS=1
ulimit -v 8388608
cd lean-src
(flock -w 600 9; timeout 120 "$lean" -j1 -s131072 AdmissionPanel.lean) 9>"$root/loom-workshop-r5/build.lock"
echo ADMISSION_EXIT:$?
(flock -w 600 9; timeout 120 "$lean" -j1 -s131072 -o "$LEAN_PATH/Math.olean" Math.lean) 9>"$root/loom-workshop-r5/build.lock"
echo MATH_EXIT:$?
(flock -w 600 9; timeout 120 "$lean" -j1 -s131072 Wrong.lean) 9>"$root/loom-workshop-r5/build.lock"
echo WRONG_EXIT:$?
