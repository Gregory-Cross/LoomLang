#!/bin/sh
set -eu
Q="$1";W="$2";L="$3";LOCK="$4"
export LEAN_PATH="$W/olean:$W";export LEAN_NUM_THREADS=1
mkdir -p "$W/olean/LoomE4" "$W/olean/Shelf4"
cd "$W/reference/lean/E4"
job(){ flock -w180 "$LOCK" sh -c 'ulimit -v 8388608; ulimit -c 0; exec timeout 150 "$@"' sh "$L" -j1 -s65536 "$@"; }
job -o "$W/olean/Borrow.olean" Borrow.lean
for m in Value Program Price Run Width Total Allowance Refused Admission Rules;do
 job -o "$W/olean/LoomE4/$m.olean" "LoomE4/$m.lean"
done
cd "$W/reference/lean/E4-shelf"
job -o "$W/olean/Shelf4/Meaning.olean" Shelf4/Meaning.lean
cd "$W"
for m in SignedMath SignedGraph; do job -o "$W/olean/$m.olean" "$m.lean"; done
