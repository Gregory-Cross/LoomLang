#!/bin/bash
set -eu
q=$1
mkdir -p "$q/tree/compiler/m2" "$q/tree/reference"
cp -a "$q/inputs/compiler/m2/"{machine,runtime,editions,integration} "$q/tree/compiler/m2/"
cp -a "$q/inputs/reference/ocaml" "$q/tree/reference/"
cp "$q/inputs/.gitattributes" "$q/tree/"
cd "$q/tree"
for p in ../inputs/cloud-deliveries/*three-installs/p/*.patch; do
 case "$p" in *04-section*) continue;; esac
 echo CHECK "$(basename "$p")"
 for m in --check apply; do
  if [ "$m" = apply ]; then m=; fi
  git apply $m --include='reference/ocaml/**' --include='compiler/m2/machine/**' --include='compiler/m2/runtime/**' --include='compiler/m2/integration/child.c' --include='.gitattributes' "$p"
 done
done
for p in ../inputs/cloud-deliveries/*edition-four-final/series/*.patch; do
 echo CHECK "$(basename "$p")"
 for m in --check apply; do
  if [ "$m" = apply ]; then m=; fi
  git apply $m --include='reference/ocaml/**' --include='compiler/m2/machine/**' --include='compiler/m2/runtime/**' --include='compiler/m2/editions/E4/**' --include='compiler/m2/integration/child.c' --include='.gitattributes' "$p"
 done
done
