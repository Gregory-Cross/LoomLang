#!/bin/bash
set -eu
I=$(realpath "$1")
W=$(realpath -m "$2")
mkdir -p "$W/reference/lean"
cp -a "$I/reference/lean/." "$W/reference/lean/"
cd "$W"
for p in "$I"/cloud-deliveries/2026-12-23-three-installs/p/{01,02,03,05,06,07,08}-*.patch "$I"/cloud-deliveries/2026-12-24-two-last-readings/a/package/{09,10,11,12,13,14}-*.patch; do
 git apply --check --include='reference/lean/**' "$p"
 git apply --include='reference/lean/**' "$p"
done
