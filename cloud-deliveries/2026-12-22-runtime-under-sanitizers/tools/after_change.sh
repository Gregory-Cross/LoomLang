#!/bin/sh
# What to run after each change of the runtime, child.c or the emitter. sh after_change.sh   Exit 0 only if every part passes.
# LOOM_LAB names the scratch folder; without it, one below the system's temporary folder. Old objects are kept by content, so a second run is faster.
cd "$(dirname "$0")" || exit 2
bad=0
part() { start=$(date +%s); "$@" > "${LOG:=$(mktemp)}" 2>&1; code=$?; tail -n 1 "$LOG" | cut -c1-200; echo "== exit $code, $(($(date +%s)-start)) s: $*"; [ $code = 0 ] || { bad=1; grep -E "^\('?(FAULT|exit)|MISSED|^FAULT" "$LOG" | head -5; }; }
part python3 -B plants.py gcc-asan clang-msan
part python3 -B corpus.py gcc-asan --part streams --jobs 4
part python3 -B devstarts.py clang-asan --mode development --jobs 4
part python3 -B own.py clang-msan --quiet --jobs 4
part python3 -B sweep.py gcc-asan --set own --short --jobs 4
part python3 -B own.py clang-asan --random 100 --seed "${SEED:-$(date +%j)}" --jobs 4
exit $bad
