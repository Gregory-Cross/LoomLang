#!/bin/bash
set -eu
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
export LEAN_PATH="$ROOT/q0573/olean:$ROOT/q0580/source-author/olean:$ROOT/q0528/work/fresh-after"
mkdir -p "$ROOT/q0580/source-author/olean/Shelf/Poly"
flock -w180 "$ROOT/loom-workshop-r5/build.lock" bash -c 'ulimit -v 8388608; timeout 180s "$@"' _ "$ROOT/q0327/toolchain/lean-4.34.0-linux/bin/lean" -j1 -s65536 "$@"
