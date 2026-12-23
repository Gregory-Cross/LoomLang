#!/bin/bash
set -eu
# Usage: bash REPLAY.sh BOUND_0299_DIR VERIFIED_REGULAR_ELF FRESH_WORK_DIR SHARED_BUILD_LOCK
# The caller first verifies all INPUT_BINDINGS files; verified executable SHA checked inside run.py.
here=$(cd "$(dirname "$0")" && pwd)
prior=$(realpath "$1"); exe=$(realpath "$2"); work=$(realpath -m "$3"); lock=$(realpath -m "$4")
mkdir -p "$work"
if [ -e "$work/model.jsonl" ]; then echo 'choose fresh work directory'; exit 2; fi
ulimit -v 1048576
timeout 180s python -B "$here/run.py" prepare --prior "$prior" --work "$work" > "$work/PREPARE.log" 2>&1
timeout 180s python -B "$here/run.py" native --prior "$prior" --work "$work" --exe "$exe" --lock "$lock" > "$work/NATIVE.log" 2>&1
mkdir -p "$work/packet"
python -B "$here/package.py" --work "$work" --delivery "$work/packet" > "$work/STATS.log"
timeout 30s python -B "$here/width-control.py" > "$work/packet/WIDTH-CONTROL.json"
