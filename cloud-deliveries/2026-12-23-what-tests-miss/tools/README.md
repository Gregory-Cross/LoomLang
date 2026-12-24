# Tools of this delivery

**The prices have changed: what now?** `bash again.sh TREE DIVISION-PRICE c12 NEW-FOLDER`. No allowance is typed in, so nothing has to be edited. Then `git diff --binary` in TREE is the new patch.

| File | What it does |
|---|---|
| `build.py` | the builder. A document in `../docs` says what it wants (`paid()`, `short_work(AT)`, `left(AT,W,C)`, ...); a first run gives the allowance |
| `add.py` | puts the documents into edition 4's set. The runner stays as it is |
| `compiled.py`, `compiled.json` | what compiled programs say of them, for `a4_set.json` |
| `second.py` | holds each record against `ev4` and `writer`, two programs written from the page alone |
| `hand.py` | a third source, for prices, ends and answers: the sums of tables E3-b and E4-b written out |
| `draw.py`, `bank_ml.py`, `table_ml.py`, `judged_ml.json` | the 150 faults of the evaluator: draw, planting, list, judgements |
| `bank_c.py`, `shim/` | the 60 faults of runtime and emitter, and the facts of RUNTIME.md |
| `closed.py`, `own_faults.py`, `rows_fail.py`, `refusals.py` | see each new document fail |
| `matrix.py`, `matrix3.py` | how often each priced row ends in each way, in the set of edition 4 and of edition 3 |
| `misses.py` | is there a document that nobody would miss? |
| `lab.py`, `ask.c`, `build_evaluator.py` | an evaluator with a planted fault, and many quick runs. `build_evaluator.py` is a copy from claude/cloud-2026-12-23-compiled-certificate |

`LOOM_TREE` = the copy of the repository, `LOOM_EV` = what `build_evaluator.py` made of it, `LOOM_WORK` = scratch, with `gcc -O2 -o $LOOM_WORK/ask ask.c`.

```sh
for p in 0 1 2 3; do python3 bank_ml.py 0 45 $p 4 > rows$p.jsonl & done; wait      # 25 minutes on four busy processors; then 45 to 154 for `order`, 45 to 300 for `name`, 45 to 60 for `price field`
python3 closed.py unseen.jsonl starts.jsonl records.jsonl                          # 40 s
python3 own_faults.py starts.jsonl records.jsonl 0 1; python3 rows_fail.py starts.jsonl 0 1; python3 refusals.py starts.jsonl
```
