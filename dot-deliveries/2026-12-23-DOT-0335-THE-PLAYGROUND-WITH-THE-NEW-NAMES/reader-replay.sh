#!/bin/bash
set -u
d="$PWD/q0335/work"; lock="$PWD/loom-workshop-r5/build.lock"; output="$PWD/q0335/delivery/READER-AMENDMENT.log"
node="$d/playground/test/names.mjs"
run() { name=$1; expected=$2; shift 2; (flock -x 9; ulimit -v 1048576; timeout 30s node --jitless --max-old-space-size=128 "$node" "$@") 9>"$lock" >"$d/reader-$name.out" 2>"$d/reader-$name.err"; rc=$?; printf '%s actual=%s expected=%s\n' "$name" "$rc" "$expected" >>"$output"; tail -1 "$d/reader-$name.err" >>"$output"; test "$rc" = "$expected" || exit 1; }
: >"$output"
run sealed 0 "$d/PANEL.jsonl" "$d/HAND-NAMES.jsonl" --sealed
run projection 0 "$d/PANEL.jsonl" "$d/HAND-NAMES.jsonl" --projection-only
run full 1 "$d/PANEL.jsonl" "$d/HAND-NAMES.jsonl"
run repair 0 "$d/PANEL-R2.jsonl" "$d/HAND-NAMES-R2.jsonl" --r2
for i in 1 2 3 4 5; do run F$i 1 "$d/PANEL.jsonl" "$d/HAND-NAMES.jsonl" F$i; done
head -1 "$d/PANEL.jsonl" >"$d/reader-truncated.jsonl"
cat "$d/PANEL.jsonl" "$d/reader-truncated.jsonl" >"$d/reader-duplicate.jsonl"
run truncated 1 "$d/reader-truncated.jsonl" "$d/HAND-NAMES.jsonl" --projection-only
run duplicate 1 "$d/reader-duplicate.jsonl" "$d/HAND-NAMES.jsonl" --projection-only
(flock -x 9; ulimit -v 1048576; timeout 10s node --jitless --max-old-space-size=128 --input-type=module -e 'import {text} from "./q0335/work/playground/test/compare.mjs"; if (text("#1") === text(1n) || text(1) !== text(1n)) process.exit(1); console.log("distinct string and integer; Number/BigInt numerical equality retained")') 9>"$lock" >>"$output" 2>&1
