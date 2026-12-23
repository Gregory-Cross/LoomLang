#!/bin/bash
set -e
export PATH=<WORKSPACE>/loom-workshop-r5/prefix/bin:$PATH
date -u +%FT%TZ > first.start
flock <WORKSPACE>/loom-workshop-r5/build.lock python3 linux-quickstart.py LoomLang loom-linux one > helper-one.log 2>&1
date -u +%FT%TZ > first.end
function run() {
 local key="$1" file="$2" out="$3"
 date -u +%FT%TZ > "$out.start"
 (ulimit -v 1048576; ulimit -f 8192; timeout 12s ./loom-linux/evaluator "$key" linked-exact program-stdin "$(wc -c < "$file")" < "$file" > "$out.jsonl") 2>"$out.stderr" || { echo $? > "$out.exit"; return 1; }
 echo 0 > "$out.exit"
 date -u +%FT%TZ > "$out.end"
 tail -n1 "$out.jsonl"
}
run B2/T03 B2-T03.json first
run B2/T03-changed changed.json changed
run E3/SkepticPair own.json own
run E3/SkepticPairRefusal refusal.json refusal
