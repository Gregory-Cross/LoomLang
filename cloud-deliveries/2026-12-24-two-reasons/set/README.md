# How the ninth patch was made

With the maker of `claude/cloud-2026-12-24-edition-four-final` (its folder `set`), on a tree with the eight patches:

1. `w_meetings.py` goes into its `docs/`. In its `add.py` the line `SOURCE` gets `"w_meetings": "claude/cloud-2026-12-24-two-reasons"`.
2. `python3 compiled_change.py FOLDER` (FOLDER has `set/`) lets `compiled.py` take "no image" for a definition by rules that may not match. Three older documents have that word already.
3. `python3 add.py TREE EVALUATOR`, then `rowsect.py TREE` (the sections of the 82 `row-*` documents as `last-lines-four` mended them), then its `seal.py TREE`.
4. `a4_set.py` through `linux/on_linux2.py`, then `compiled.py TREE REPORT.json`, then `a4_set.py` again.
5. `gap.py TREE EVALUATOR LOOM-E3 SET-FOLDER`: the one start of edition 3, with its twin. LOOM-E3 is `contrib/evaluator-rust`, built.

Of the older lines none changes: the difference in SET, KEYS, `expected.tsv` and `starts.jsonl` has only new lines. `grid.py` puts the 515 starts of this folder into the test folder of a scratch tree, so that `a4_set.py` and the Lean check `testset.py` can run them.
