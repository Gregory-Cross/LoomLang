#!/bin/sh
# run-sets.sh LOOM.js EVALUATOR REPOSITORY   all sets of both editions and the second set
E=$3/compiler/m2/editions; H=$(dirname "$0"); export ROWS=${ROWS-1}
node $H/compare.cjs "$1" "$2" $E/E4/tests/starts.jsonl "Edition 4, the set"
node $H/compare.cjs "$1" "$2" $E/E3/tests/documents,$E/E3/derived,$E/E3/gaps,$E/E3/mixed,$E/E3/prices,$E/E3/byte-cases.json "Edition 3, the set, the files beside the page and the byte cases"
node $H/compare.cjs "$1" "$2" $3/contrib/second-set/documents "Second set of edition 3"
