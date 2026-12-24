#!/bin/bash
set -eu
: "${LEAN_BIN:?path to lean 4.34.0}"
: "${BUILD_LOCK:?dedicated build lock path}"
flock -w 180 "$BUILD_LOCK" bash -c 'ulimit -v 8388608; exec timeout 120s "$@"' _ "$LEAN_BIN" -j1 -s131072 "$@"
