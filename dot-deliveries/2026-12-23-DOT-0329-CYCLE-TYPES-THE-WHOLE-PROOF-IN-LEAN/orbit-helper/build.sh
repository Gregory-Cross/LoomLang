#!/bin/bash
set -eu
cd "$(dirname "$0")"
exec 9>../../loom-workshop-r5/build.lock
flock 9
ulimit -v 1048576
export LEAN_PATH=../build:../helper:.
timeout 5s ../../q0324/toolchain/lean-4.19.0-linux/bin/lean -j1 -o "$1.olean" "$1.lean"
