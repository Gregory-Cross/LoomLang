#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
q="$PWD"; root="$(dirname "$q")"
(
flock 9
ulimit -v 4194304
cd build-before
export PATH="$root/loom-workshop-r5/prefix/bin:$PATH"
ocamlopt -version
ocamlopt -open Compat -c program.ml
ocamlopt -open Compat -c admission.ml
ocamlopt -open Compat -c driver.ml
ocamlopt -o evaluator compat.cmx nat.cmx json.cmx json_in.cmx probe_switch.cmx core.cmx resolved_graph.cmx arithmetic.cmx program.cmx admission.cmx driver.cmx
) 9>"$root/loom-workshop-r5/build.lock"
