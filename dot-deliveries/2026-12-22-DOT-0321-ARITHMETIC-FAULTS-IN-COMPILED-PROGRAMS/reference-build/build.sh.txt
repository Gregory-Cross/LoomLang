#!/usr/bin/env bash
# Usage: bash build.sh PREPARED PREFIX FRESH_BUILD_DIR SHARED_BUILD_LOCK
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
prepared=$(realpath "$1")
prefix=$(realpath "$2")
out=$(realpath -m "$3")
lock=$(realpath -m "$4")
[[ -d "$prepared/staged" && -x "$prefix/bin/ocamlopt" ]]
[[ "$("$prefix/bin/ocamlopt" -version)" == 4.14.1 ]]
# Build-only slot; caller must not already hold this same flock.
exec 9>"$lock"
flock 9
ulimit -v 1048576
mkdir "$out"
cd "$out"
cp "$prepared"/staged/*.ml "$prepared"/staged/*.mli .
cp "$here/compat.ml" .
opt="$prefix/bin/ocamlopt"
export PATH="$prefix/bin:$PATH"
"$opt" -config > ocaml-config.txt
"$opt" -c compat.ml
for m in nat json json_in probe_switch core resolved_graph arithmetic program admission driver; do
    if [[ -f "$m.mli" ]]; then "$opt" -open Compat -c "$m.mli"; fi
    "$opt" -open Compat -c "$m.ml"
done
"$opt" -o evaluator     compat.cmx nat.cmx json.cmx json_in.cmx probe_switch.cmx core.cmx     resolved_graph.cmx arithmetic.cmx program.cmx admission.cmx driver.cmx
sha256sum evaluator > executable.sha256
