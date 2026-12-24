#!/bin/bash
# From a new card scratch with only SHA-bound inputs.
set -eu
q=$1
mkdir "$q/tree"
cp -a "$q/inputs/reference" "$q/inputs/compiler" "$q/inputs/examples" "$q/inputs/.gitattributes" "$q/tree/"
cd "$q/tree"
for p in ../inputs/cloud-deliveries/*three-installs/p/*.patch; do
 case "$p" in *04-section*) continue;; esac
 echo CHECK "$(basename "$p")"
 for mode in --check apply; do
  if [ "$mode" = apply ]; then mode=; fi
  git apply $mode --include='reference/ocaml/**' --include='examples/**' --include='compiler/m2/machine/**' --include='compiler/m2/runtime/**' --include='compiler/m2/integration/child.c' --include='.gitattributes' "$p"
 done
done
for p in ../inputs/cloud-deliveries/*edition-four-final/series/*.patch; do
 echo CHECK "$(basename "$p")"
 for mode in --check apply; do
  if [ "$mode" = apply ]; then mode=; fi
  git apply $mode --include='reference/ocaml/**' --include='compiler/m2/machine/**' --include='compiler/m2/runtime/**' --include='compiler/m2/editions/E4/**' --include='compiler/m2/integration/child.c' --include='.gitattributes' "$p"
 done
done
sha256sum reference/ocaml/src/program.ml
# Return to outer directory, then build under shared flock with OCaml4.14.1 in PATH:
# python -B q0574/tree/reference/ocaml/linux-quickstart.py q0574/build build
