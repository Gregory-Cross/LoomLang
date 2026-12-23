#!/bin/bash
# LEAN and shared LOCK must name the reviewed toolchain and shared slot.
# Run inside delivery; BUILD must be a new scratch directory.
set -u
LEAN=$1; LOCK=$2; BUILD=$3
mkdir -p "$BUILD"
export LEAN_PATH="$BUILD"
run() {
 printf '\n--- %s\n' "$*"
 flock "$LOCK" bash -c 'ulimit -v 1048576; timeout 5s "$@"' _ "$LEAN" -j1 "$@"
 printf 'EXIT=%s\n' "$?"
 sleep 0.15
}
run CycleType.lean
run -o "$BUILD/CertificateCore.olean" CertificateCore.lean
run -o "$BUILD/CertificateEdges.olean" CertificateEdges.lean
for f in lean-finite/*.lean; do run "$f"; done
run StateAlgebra.lean
run Reflection.lean
for f in lean-refl/*.lean lean-chunk-r2/*.lean lean-chunk-r3/*.lean lean-chunk-r4/*.lean; do run "$f"; done
