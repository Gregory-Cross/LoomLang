#!/bin/bash
set -euo pipefail
q=$(realpath "$1"); root=$(dirname "$q"); p="$root/loom-workshop-r5/prefix"; d="$q/inputs/dot-deliveries/2026-12-22-DOT-0302-A-WORKSHOP-ON-YOUR-MACHINE/evaluator"
bash "$d/build.sh" "$q/prepared" "$p" "$q/build" "$root/loom-workshop-r5/build.lock"
