#!/usr/bin/env bash
set -euo pipefail
# run from card folder, argument existing OCaml 4.14.1 prefix, shared flock
prefix=$(realpath "$1")
lock=$(realpath "$2")
test "$("$prefix/bin/ocamlopt" -version)" = 4.14.1
exec 9>"$lock"
flock -x 9
ulimit -v 1048576
mkdir build
cp prepare/staged/* delivery/compat.ml build/
cd build
export PATH="$prefix/bin:$PATH"
ocamlopt -version
gcc --version | head -1
ocamlopt -c compat.ml
for m in nat json json_in probe_switch core resolved_graph arithmetic program admission driver; do
  if [ -f "$m.mli" ]; then ocamlopt -open Compat -c "$m.mli"; fi
  ocamlopt -open Compat -c "$m.ml"
done
ocamlopt -o evaluator compat.cmx nat.cmx json.cmx json_in.cmx probe_switch.cmx core.cmx resolved_graph.cmx arithmetic.cmx program.cmx admission.cmx driver.cmx
sha256sum evaluator
