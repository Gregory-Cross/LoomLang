#!/bin/bash
# Usage: bash run-folder.sh WORKSHOP EXPLICIT_PUBLIC_START_FOLDER NEW_RESULTS_DIR
set -euo pipefail
test "$#" -eq 3
here=$(cd -- "$(dirname -- "$0")" && pwd)
root=$(realpath "$1")
folder=$(realpath "$2")
out=$(realpath -m "$3")
test -x "$root/evaluator/evaluator"
timeout 1800 flock "$root/build.lock" python -B "$here/evaluator/check.py" folder --exe "$root/evaluator/evaluator" --folder "$folder" --out "$out"
