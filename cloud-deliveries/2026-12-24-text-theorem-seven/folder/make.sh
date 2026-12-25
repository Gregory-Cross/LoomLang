#!/bin/bash
# make.sh TREE [CHANGE]   after a change of the .lean files in TREE/reference/lean/E4-text: list, check, patch.
# TREE: a clone at e2c7b8b8 with the folder in it (here: $S/p6). CHANGE: a diff that is applied first (git apply, paths from the root of the clone).
# Give it the lock: it takes it itself for each step that builds. About 15 minutes, at most some 6 GB.
set -euo pipefail
# set PATH to Lean 4.34.0 first
TREE=$1; OUT=$S/p6out; F=reference/lean/E4-text; BASE=e2c7b8b8; export LEAN_NUM_THREADS=1
cd "$TREE"
if [ $# -gt 1 ]; then git apply --check "$2"; git apply "$2"; fi
cd $F
a=$(grep -cE '^  [cr]_[A-Za-z]+ :' Text/Assumed.lean); b=$(sed -n '/^structure Starts/,/^def/p' Text/Begins.lean | grep -cE '^  s_[a-z]+ :')
echo "suppositions: $a + $b; README must say so:"; grep -oE "The suppositions are [0-9]+|[0-9]+ stand in .[A-Za-z]+.|the [0-9]+ properties" README.md Text/Begins.lean
echo "1  what moved, and the new list"
flock $S/lean.lock lake build Text Texts LoomE4.Decode | tail -1
[ "${KEEP:-}" ] || flock $S/lean.lock python3 -B checks/fingerprints.py --texts --write | grep -v '^  read' | cut -c1-600 | tee $OUT/moved.log
echo "2  the whole check"
flock $S/lean.lock python3 -B checks/check.py --texts | tee $OUT/check.log
grep -q ' 0 moved or new' $OUT/check.log
echo "3  the patch"
rm -rf checks/__pycache__
cd "$TREE"; git add -N $F; git diff --binary $BASE -- $F > $OUT/E4-text-main.patch; git reset -q $F
rm -rf $OUT/try; git clone -q "$TREE" $OUT/try; cd $OUT/try; git checkout -q $BASE; git apply --check --whitespace=error-all $OUT/E4-text-main.patch; git apply $OUT/E4-text-main.patch
diff -r --exclude=.lake $F "$TREE/$F" && echo "the patch gives the folder"; git status --short; rm -rf $OUT/try
awk 'length($0)>0' $OUT/E4-text-main.patch | grep '^+++ ' | awk '{print length($2)}' | sort -n | tail -1
sha256sum $OUT/E4-text-main.patch
echo "4  faults (long; not run here): python3 -B checks/faults.py --texts"
