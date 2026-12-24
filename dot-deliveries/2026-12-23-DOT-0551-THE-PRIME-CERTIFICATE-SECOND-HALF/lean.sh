#!/bin/bash
set -euo pipefail
ROOT=$(cd ..; pwd)
LEAN_PATH="$PWD/work/olean:$ROOT/q0547/work/olean:$ROOT/q0528/work/fresh-after" flock -w 180 "$ROOT/loom-workshop-r5/build.lock" bash -c 'ulimit -v 8388608; python -B delivery/measure.py timeout 120s "$@"' _ "$ROOT/q0327/toolchain/lean-4.34.0-linux/bin/lean" -j1 -s131072 "$@"
