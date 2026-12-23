#!/usr/bin/env bash
# Run from any location; all outputs to explicitly named new scratch WORK.
set -eu
: "${LEAN:?absolute Lean4.19.0 binary path required}"
: "${WORK:?absolute NEW scratch directory path required}"
: "${LOCK:?absolute shared lock path required}"
case "$WORK" in /*) ;; *) exit 2;; esac
case "$LEAN" in /*) ;; *) exit 2;; esac
case "$LOCK" in /*) ;; *) exit 2;; esac
if test -e "$WORK"; then echo 'WORK must not already exist'; exit 2; fi
mkdir "$WORK"
cd "$(dirname -- "$0")"
export LEAN WORK LOCK
"$LEAN" --version
while IFS= read -r s; do
  name=$(basename "$s" .lean)
  printf '\nBEGIN %s\n' "$s"
  ok=0
  for attempt in 1 2 3; do
    echo "ATTEMPT=$attempt $s"
    test ! -e "$WORK/$name.olean" || { echo 'Refusing existing possibly incomplete artifact'; exit 1; }
    if flock "$LOCK" bash -c 'ulimit -v 1048576; export LEAN_PATH="$WORK"; cd "$(dirname -- "$2")"; timeout 5s "$LEAN" -j1 -o "$WORK/$1.olean" "$(basename -- "$2")"' _ "$name" "$s"; then
      echo "EXIT=0 $s attempt $attempt"
      ok=1; break
    else
      e=$?; echo "EXIT=$e $s attempt $attempt"
    fi
    sleep .15
  done
  test "$ok" = 1 || exit 1
  sleep .15
done < BUILD-ORDER.txt
flock "$LOCK" bash -c 'ulimit -v 1048576; export LEAN_PATH="$WORK"; timeout 5s "$LEAN" -j1 --run Test.lean PARTITIONS.txt' > "$WORK/actual.tsv"
cmp "$WORK/actual.tsv" ACTUAL-WITNESSES-R4.tsv
flock "$LOCK" bash -c 'ulimit -v 1048576; python3 -B test_witness.py check "$WORK/actual.tsv"'
flock "$LOCK" bash -c 'ulimit -v 1048576; python3 -B check_signed_order.py "$WORK/actual.tsv"'
echo 'REPLAY COMPLETE'
