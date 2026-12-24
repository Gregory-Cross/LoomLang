# Tools of this delivery

`LOOM_WORKDIR` is a folder that holds `second/writer`. A variant is `draft`, `c1` (change 1), `c2` (change 2) or `c12` (both).

| File | What it does |
|---|---|
| `setbuild.py TREE VARIANT` | makes the test set of edition 4 anew in TREE: the same 552 documents, new grants where a price decides, records by the second writer. With `draft` it gives the draft's own set back, byte for byte |
| `readme.py TREE` | counts the keys, asks an exact solver whether a smaller choice shows them all (needs scipy), renews the digests |
| `upd.py TREE VARIANT EVALUATOR` | the stored prices in `a4_compared.json`, `stream_compare_test.json`, `plan_runs.py`. It stops if the evaluator says something else than the second writer |
| `regrant.py` | keeps what a start is for when a price changes |
| `finish.py EVALUATOR`, in TREE | the example line and the digests of EDITION.md |
| `repin.py OLD NEW` | the digests of the evaluator's sources; not mine, from claude/cloud-2026-12-23-evaluator-next |

`../second` was written by a subagent that had the pages alone. `writer` and `ev4.py` are two older programs, each changed separately by it.
