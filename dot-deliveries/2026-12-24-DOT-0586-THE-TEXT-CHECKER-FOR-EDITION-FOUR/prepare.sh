#!/bin/bash
set -eu
I=$(realpath "$1"); W=$(realpath -m "$2");mkdir -p "$W/compiler/m2"
for sub in machine runtime editions integration development; do cp -a "$I/compiler/m2/$sub" "$W/compiler/m2/"; done
mkdir -p "$W/examples"
P="$I/cloud-deliveries/2026-12-24-last-lines-four/series"
cd "$W"
for p in "$P"/[1-8]-*.patch; do
 git apply --check --include='compiler/m2/machine/**' --include='compiler/m2/runtime/**' --include='compiler/m2/editions/**' --include='compiler/m2/development/**' --include='compiler/m2/integration/**' --include='examples/15-divisible-by-three/**' "$p"
 git apply --include='compiler/m2/machine/**' --include='compiler/m2/runtime/**' --include='compiler/m2/editions/**' --include='compiler/m2/development/**' --include='compiler/m2/integration/**' --include='examples/15-divisible-by-three/**' "$p"
done
