#!/bin/bash
set -eu
q=$1;t=$2
mkdir -p "$t/compiler"
cp -a "$q/inputs/compiler/m2" "$t/compiler/"
cp -a "$q/inputs/examples" "$t/"
cd "$t"
p="$q/inputs/cloud-deliveries/2026-12-24-last-lines-four/series"
for f in "$p"/*.patch; do
 git apply --check --include='compiler/m2/**' --include='examples/**' "$f"
 git apply --include='compiler/m2/**' --include='examples/**' "$f"
done
mkdir -p variants592
cp "$q"/inputs/dot-deliveries/*0592*/measurement/{grid.py,p13measure.py,measure.py,tuple-e3.json,tuple-e4.json,packed-e4.json,p13tuple-e4.json,p13packed-e4.json} variants592/
cp "$q"/inputs/dot-deliveries/*0588*/program-e4.json variants588.json
