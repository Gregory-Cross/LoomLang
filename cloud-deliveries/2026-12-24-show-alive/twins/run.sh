#!/bin/sh
# usage: run.sh TOOL EVALUATOR      two pairs of programs; each pair has one record, byte for byte, and two peaks
cd "$(dirname "$0")"; T=$(mktemp -d)
for n in inner outer round waits; do $2 hand/twins ordinary program-stdin $(wc -c < $n.json) < $n.json > $T/$n || echo "no record: $n"; echo "$n: $(sha256sum < $T/$n | cut -c1-16)  $(python3 $1 $n.json $T/$n --json)"; done
cmp $T/inner $T/outer && cmp $T/round $T/waits && echo "the records of each pair are equal"; rm -r $T
