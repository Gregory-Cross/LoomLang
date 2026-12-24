#!/bin/sh
# run.sh EVALUATOR TEXT [RECORD]: text -> document -> reference evaluator -> ending and price
here=$(dirname "$0"); r=${3:-$(mktemp)}; d=$(mktemp)
python3 -B "$here/../tool/loomtext.py" doc "$2" | tr -d '\n' > "$d" || exit 2
key=$(python3 -c 'import json,sys;x=json.load(open(sys.argv[1]));print(x["batch"]+"/"+x["start"])' "$d") || exit 2
"$1" "$key" ordinary program-stdin "$(wc -c < "$d")" < "$d" > "$r" || exit 2
python3 -c 'import json,sys
x=[json.loads(l) for l in open(sys.argv[1])]; p=[r["committed_pair"] for r in x if "committed_pair" in r]
print(json.dumps(x[-1].get("projection",x[-1]).get("result",x[-1]),ensure_ascii=False)[:300], p[-1] if p else None, len(x), "lines")' "$r"
