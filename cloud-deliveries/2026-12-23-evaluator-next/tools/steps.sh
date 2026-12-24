#!/bin/sh
# steps.sh TREE FROM TO: applies the edits FROM..TO, makes the pins after each, and commits each (a scratch tree).
set -e; T=$(cd "$(dirname "$0")" && pwd); cd "$1"
for n in $(seq $2 $3); do
  rm -rf ../old-tree; mkdir ../old-tree; git archive HEAD reference/ocaml compiler/m2/development | tar x -C ../old-tree
  python3 -B $T/edits.py . $n; python3 -B $T/repin.py ../old-tree .
  git add -A; git commit -q -m "step $n"; done; rm -rf ../old-tree
