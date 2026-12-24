#!/bin/sh
# Does the second program write the same sheets?   sh agree.sh DELIVERY EVALUATOR SCRATCH
set -e; D=$1; E=$2; W=$3; mkdir "$W"; same=0
for r in "$D"/runs/*; do n=$(basename "$r"); cp -r "$r" "$W/$n"; rm "$W/$n/run.json"
  python3 -c "import json,sys;s=json.load(open(sys.argv[1]));print(s['observer'],'null' if s['exit'] is None else s['exit'],sep='\t')" "$r/run.json" > "$W/$n/observer-exit.tsv"
  node "$D/second/second.mjs" "$W/$n" "$E" > "$W/$n.json"; if cmp "$W/$n.json" "$r/run.json"; then same=$((same+1)); else echo "OTHER SHEET $n"; fi; done
echo "$same sheets the same"
n=01-divmod-0-1-F; printf ' ' >> "$W/$n/record.jsonl"; node "$D/second/second.mjs" "$W/$n" "$E" | cmp -s - "$D/runs/$n/run.json" && echo "PLANTED BYTE NOT SEEN" || echo "a planted byte gives another sheet"
