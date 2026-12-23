#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
root="$(cd .. && pwd)"
builder=$(find inputs/dot-deliveries -path '*/evaluator/build.sh' -print -quit)
for n in old new probe-old probe-new; do
 echo BUILD "$n"
 timeout 900 bash "$builder" "$n-prepared" "$root/loom-workshop-r5/prefix" "$n-build" "$root/loom-workshop-r5/build.lock"
done
