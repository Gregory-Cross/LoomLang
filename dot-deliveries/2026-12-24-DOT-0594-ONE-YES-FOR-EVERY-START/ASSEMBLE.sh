#!/bin/bash
set -eu
q=$1
mkdir -p "$q/tree/compiler"
cp -a "$q/inputs/compiler/m2" "$q/tree/compiler/"
cd "$q/tree"
p=../inputs/cloud-deliveries/2026-12-24-last-lines-four/series
for f in "$p"/*.patch; do
 git apply --check --include='compiler/m2/**' "$f"
 git apply --include='compiler/m2/**' "$f"
done
git apply --check --include='examples/15-divisible-by-three/**' "$p/5-last-place.patch"
git apply --include='examples/15-divisible-by-three/**' "$p/5-last-place.patch"
