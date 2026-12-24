#!/bin/sh
set -eu
W="$1"; LEAN="$2"; LOCK="$3"; shift 3
flock -w 180 "$LOCK" sh -c 'ulimit -v 8388608; ulimit -c 0; export LEAN_PATH="$1/olean"; cd "$1/lean-src"; shift; timeout 150 "$@"' sh "$W" "$LEAN" -j1 -s65536 "$@"
