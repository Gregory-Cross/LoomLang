#!/bin/sh
set -eu
Q="$1"; W="$2"; L="$3"; LOCK="$4"
export LEAN_PATH="$W/oleans"; export LEAN_NUM_THREADS=1
mkdir -p "$LEAN_PATH/LoomE3"
cd "$W/reference/lean/E3"
for m in Value Program Price Run Total Allowance Width; do
 flock -w 180 "$LOCK" sh -c 'ulimit -v 8388608; ulimit -c 0; exec timeout 150 "$@"' sh "$L" -j1 -s65536 -o "$LEAN_PATH/LoomE3/$m.olean" "LoomE3/$m.lean"
done
cp "$Q/delivery/Allowance642.lean" Allowance642.lean
flock -w 180 "$LOCK" sh -c 'ulimit -v 8388608; ulimit -c 0; exec timeout 150 "$@"' sh "$L" -j1 -s65536 Allowance642.lean
