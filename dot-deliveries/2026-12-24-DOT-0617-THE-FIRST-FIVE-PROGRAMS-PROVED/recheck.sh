#!/bin/bash
set -euo pipefail
# Pass exact staged source dir, exact Lean installation, and shared lock file.
T=$1
LEANBIN=$2
export PATH="$LEANBIN:$PATH"
LOCK=$3
# Re-read theorem kernel objects; E4 and E3 separate module roots.
for variant in e4 e3; do
 if [ "$variant" = e4 ]; then export LEAN_PATH="$T/olean:$T"; cd "$T"; else export LEAN_PATH="$T/e3:$T/olean"; cd "$T/e3"; fi
 export LEAN_NUM_THREADS=1
 flock -w180 "$LOCK" bash -c 'ulimit -v 8388608; time timeout 150s "$@"' _ "$LEANBIN/leanchecker" Program01 Program02 Program03 Program04 Program05 Proved01 Proved02 Proved03 Proved04 Proved05
done
