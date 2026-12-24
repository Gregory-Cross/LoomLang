#!/bin/bash
set -eu
export PATH="$PWD/loom-workshop-r5/prefix/bin:$PATH"
ulimit -v 4194304
M=q0588/measurement
mkdir -p "$M/oldtree/reference/ocaml"
cp -r q0588/inputs/reference/ocaml/{src,run.py,PROGRAM-INPUT.md,linux-quickstart.py} "$M/oldtree/reference/ocaml/"
timeout 120 python -B "$M/oldtree/reference/ocaml/linux-quickstart.py" "$M/oldbuild" build
timeout 120 python -B "$M/tree/reference/ocaml/linux-quickstart.py" "$M/newbuild" build
