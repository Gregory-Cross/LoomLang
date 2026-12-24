#!/bin/bash
set -e
cd "$1/reference/lean/E4"
export LEAN_PATH="$1/olean"
"$2" -j1 -s65536 -o "$1/olean/Borrow.olean" Borrow.lean; echo 'Borrow ok'
for m in Value Program Price Run; do "$2" -j1 -s65536 -o "$1/olean/LoomE4/$m.olean" "LoomE4/$m.lean"; echo "$m ok"; done
