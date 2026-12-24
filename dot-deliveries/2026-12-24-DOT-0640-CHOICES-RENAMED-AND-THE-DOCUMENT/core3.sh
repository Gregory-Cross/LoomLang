#!/bin/bash
set -e
cd "$1/reference/lean/E3"
export LEAN_PATH="$1/olean"
for m in Value Program Price Run; do "$2" -j1 -s65536 -o "$1/olean/LoomE3/$m.olean" "LoomE3/$m.lean"; echo "$m ok"; done
