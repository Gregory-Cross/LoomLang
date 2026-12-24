#!/bin/bash
set -eu
# In q0521, after blind freeze only.
export PATH="$(realpath ../loom-workshop-r5/prefix/bin):$PATH"
flock ../loom-workshop-r5/build.lock timeout 180s python -B work/reference/ocaml/linux-quickstart.py "$(realpath -m build-ref)" build
