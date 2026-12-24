#!/bin/bash
set -eu
ROOT=$(cd "$(dirname "$0")/.." && pwd)
export LEAN_PATH="$ROOT/q0587/olean:$ROOT/q0583/fresh-olean"
flock -w180 "$ROOT/loom-workshop-r5/build.lock" bash -c 'ulimit -v 8388608; time timeout 120s "$@"' _ "$ROOT/q0327/toolchain/lean-4.34.0-linux/bin/lean" -j1 -s65536 "$@"
