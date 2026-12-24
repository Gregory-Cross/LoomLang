#!/bin/bash
set -eu
: "${LEAN_BIN:?path to lean 4.34.0}"
: "${E3_CACHE:?path to verified built core modules}"
: "${BUILD_LOCK:?dedicated lock path}"
export LEAN_PATH="$PWD/olean:$E3_CACHE"
flock -w 180 "$BUILD_LOCK" bash -c 'ulimit -v 8388608; exec timeout 120s "$@"' _ "$LEAN_BIN" -j1 -s131072 "$@"
