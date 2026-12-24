#!/bin/sh
# Usage: stage.sh /absolute/card-inputs /absolute/fresh-work
set -eu
I="$1";W="$2"
mkdir -p "$W/tree/reference" "$W/tree/compiler/m2"
cp -a "$I/reference/lean" "$W/tree/reference/"
cp -a "$I/reference/ocaml" "$W/tree/reference/"
cp -a "$I/compiler/m2/editions" "$W/tree/compiler/m2/"
cp -a "$I/examples" "$W/tree/"
for p in "$I"/cloud-deliveries/2026-12-24-last-lines-four/series/[1-8]-*.patch
do
 (cd "$W/tree";git apply --include='reference/lean/**' --include='reference/ocaml/**' --include='compiler/m2/editions/**' "$p")
done
for p in "$I"/cloud-deliveries/2026-12-24-proofs-joined/e3/*.patch "$I"/cloud-deliveries/2026-12-24-proofs-joined/e4/*.patch
do
 (cd "$W/tree";git apply --include='reference/lean/**' "$p")
done
