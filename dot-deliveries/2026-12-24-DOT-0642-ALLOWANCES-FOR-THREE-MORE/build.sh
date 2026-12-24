#!/bin/sh
set -eu
Q="$1"; W="$2"; LOCK="$3"
mkdir -p "$W/tree/reference" "$W/tree/compiler/m2"
cp -a "$Q/inputs/reference/ocaml" "$W/tree/reference/"
cp -a "$Q/inputs/compiler/m2/editions" "$W/tree/compiler/m2/"
cp "$Q/inputs/.gitattributes" "$W/tree/"
flock -w 180 "$LOCK" sh -c 'ulimit -v 4194304; ulimit -c 0; timeout 150 python -B "$1/tree/reference/ocaml/linux-quickstart.py" "$1/ref-build" build' sh "$W"
