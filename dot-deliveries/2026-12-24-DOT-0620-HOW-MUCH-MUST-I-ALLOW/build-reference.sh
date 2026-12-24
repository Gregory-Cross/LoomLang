#!/bin/bash
set -euo pipefail
T=$1
PREFIX=$2
LOCK=$3
export PATH="$PREFIX/bin:$PATH"
flock -w180 "$LOCK" timeout 150s python -B "$T/reference/ocaml/linux-quickstart.py" "$T-refbuild" build
