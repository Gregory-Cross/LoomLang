#!/bin/sh
# drawn.sh LOOM.js EVALUATOR PREFIX   the four drawn parts PREFIX-1140.jsonl ... side by side
H=$(dirname "$0"); T=$(mktemp -d)
for s in 1140 1141 1142 1143; do JOBS=2 ROWS=${ROWS-1} node $H/compare.cjs "$1" "$2" $3-$s.jsonl "Drawn, seed $s" > $T/$s 2>&1 & done
wait; cat $T/*
