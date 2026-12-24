From a scratch copy and the named public inputs only, verify INPUT_BINDINGS shard SHA/length. Stage reference, examples, compiler/m2/editions. Apply final eight E4 patches scoped to those directories and one-shelf07–11 scoped to examples; check all 18 regular source locks. Build regular evaluator per bound linux-quickstart.py (OCaml4.14.1, bound List shim) or reuse only exact source-matched regular build. Reference binary path $WORK/ref-build/evaluator. The input file $LOOMTEXT is named bound written-form tool/loomtext.py. Each launch below acquires the same shared build/run lock ($LOCK), capped.
```sh
python3 -B census.py "$TREE" "$BOUND_0638" > counts-replay.json
python3 -B run-text.py "$WORK" "$LOOMTEXT" text text-replay.jsonl "$LOCK" translated-replay
python3 -B run-mistakes.py "$WORK" mistakes mistakes-replay.jsonl "$LOCK"
python3 -B run-text.py "$WORK" "$LOOMTEXT" reader reader-replay.jsonl "$LOCK" reader-translated-replay
python3 -B check.py
```
The replay commands use fresh output paths outside the delivery, not overwrite immutable logs. Compare replay result/paid/hash to exact original rows; host timing may differ. Current check.py reads frozen captured rows and exact source files only. No raw events saved.
