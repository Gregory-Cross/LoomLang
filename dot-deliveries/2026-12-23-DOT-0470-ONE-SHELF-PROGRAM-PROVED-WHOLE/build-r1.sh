#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../lean-src"
root="$(cd ../.. && pwd)"
export PATH="$root/q0327/toolchain/lean-4.34.0-linux/bin:$PATH"
export LEAN_NUM_THREADS=1
ulimit -v 8388608
lean --version
flock -w 900 "$root/loom-workshop-r5/build.lock" timeout 600 lake --no-cache build
