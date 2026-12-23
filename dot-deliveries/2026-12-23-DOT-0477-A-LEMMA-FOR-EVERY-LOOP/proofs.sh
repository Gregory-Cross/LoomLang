#!/bin/bash
set -eu
root="$(cd "$(dirname "$0")/../.." && pwd)"
cd "$root"
ulimit -v 8388608
export LEAN_PATH="$root/q0477/olean" LEAN_NUM_THREADS=1
lean="$root/q0327/toolchain/lean-4.34.0-linux/bin/lean"
"$lean" -j1 -s131072 -o q0477/olean/ContextLoop.olean q0477/delivery/ContextLoop.lean
"$lean" -j1 -s131072 -o q0477/olean/Shelf.olean q0477/inputs/dot-deliveries/2026-12-23-DOT-0470-ONE-SHELF-PROGRAM-PROVED-WHOLE/Shelf.lean
"$lean" -j1 -s131072 q0477/delivery/UseShelf.lean
