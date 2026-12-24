#!/bin/bash
set -euo pipefail
ROOT=$(cd "$(dirname "$0")/../.." && pwd)
export LEAN_PATH="$ROOT/q0572/olean:$ROOT/q0570/olean:$ROOT/q0528/work/fresh-after"
flock -w180 "$ROOT/loom-workshop-r5/build.lock" bash -c 'ulimit -v 8388608; time timeout 120s "$@"' _ "$ROOT/q0327/toolchain/lean-4.34.0-linux/bin/lean" -j1 -s65536 "$@"
