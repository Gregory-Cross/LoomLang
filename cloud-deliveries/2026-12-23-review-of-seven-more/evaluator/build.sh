#!/bin/sh
# Linux build of the regular reference evaluator. usage: build.sh REPOSITORY NEW_EMPTY_FOLDER
# needs OCaml 4.14 and zarith (Ubuntu: ocaml-nox libzarith-ocaml-dev ocaml-findlib)
set -e
here=$(cd "$(dirname "$0")" && pwd); cd "$2"
python3 -B "$here/stage.py" "$1"
cp "$here/compat.ml" .
o="ocamlfind ocamlopt -package zarith"
$o -c compat.ml; l=compat.cmx
for m in nat json json_in probe_switch core resolved_graph arithmetic program admission driver; do
  if [ -f $m.mli ]; then $o -open Compat -c $m.mli; fi
  $o -w -a -open Compat -c $m.ml; l="$l $m.cmx"
done
$o -linkpkg $l -o evaluator
