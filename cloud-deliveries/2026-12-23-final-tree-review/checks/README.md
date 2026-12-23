# The checks

They need Linux, gcc, mingw, OCaml 4.14 and Python 3.13. `LOOM_CHECKS` is the folder `checks` of `cloud-2026-12-23-review-of-compiled-seven` (its `both.py` builds and runs an image, `on_linux.py` runs a test of the repository). `LOOM_TREE` is the tree with the patches, `LOOM_EVALUATOR` its evaluator, `LOOM_WORK` a scratch folder with `objects` and `images`. `steps.sh`, `plant.py`, `objs.py` and `tokens.py` expect the trees under one folder `W`: `base` (main), `tree` (all five patches), `s1` to `s5` (after each step), `ev/new/evaluator`.

| File | What it does |
|---|---|
| `steps.sh K` | the tests that belong to step K, on that commit alone |
| `draw.py`, `fuzz.py FROM TO` | drawn programs, image against evaluator |
| `stops.py K N` | a stop at every event of twenty programs |
| `big.py OP`, `huge.py OP A B SEED`, `divs.py FROM TO` | long numbers, also against Python's own arithmetic |
| `collect.py`, `oldnew.py` | every start that main keeps, old evaluator against new |
| `ctext.py`, `objs.py`, `tokens.py` | program text, object code and tokens of editions 1 to 3 |
| `pg.py TREE` | the C text for the 508 documents, with the place holder or with the page of the edition |
| `plant.py N` | my fifteen faults, committed before I opened the author's list |
