#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
q="$PWD"; root="$(dirname "$q")"
(
flock 9
ulimit -v 4194304
cd build
export PATH="$root/loom-workshop-r5/prefix/bin:$PATH"
ocamlopt -version
ocamlopt -c compat.ml
for m in nat json json_in probe_switch core resolved_graph arithmetic program admission driver; do
    if [[ -f "$m.mli" ]]; then ocamlopt -open Compat -c "$m.mli"; fi
    ocamlopt -open Compat -c "$m.ml"
done
ocamlopt -o evaluator compat.cmx nat.cmx json.cmx json_in.cmx probe_switch.cmx core.cmx resolved_graph.cmx arithmetic.cmx program.cmx admission.cmx driver.cmx
) 9>"$root/loom-workshop-r5/build.lock"
