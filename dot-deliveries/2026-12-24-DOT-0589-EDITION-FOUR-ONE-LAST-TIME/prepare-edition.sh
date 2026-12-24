#!/bin/bash
set -eu
I=$(realpath "$1");W=$(realpath -m "$2");mkdir -p "$W/compiler/m2/editions"
cp -a "$I/compiler/m2/editions/." "$W/compiler/m2/editions/"
cd "$W"
for p in "$I"/cloud-deliveries/2026-12-24-last-lines-four/series/[1-8]-*.patch; do
 git apply --check --include='compiler/m2/editions/**' "$p"
 git apply --include='compiler/m2/editions/**' "$p"
done
