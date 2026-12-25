# The scripts

Python 3.9 or later; for those with Lean, `lake` and `lean` 4.34.0 in the PATH and the folder built. ROOT is a clone of main.

| | |
|---|---|
| `page.py FILE…` | my rules as a program: what a document says, or the number of the rule that it breaks |
| `set.py ROOT` | the same on the 895 documents of edition 4's set |
| `dump.lean` | in `reference/lean/E4`: `lake env lean --run dump.lean LIST` prints what the Lean reader hands over for each file named in LIST |
| `beside.py DUMP LIST` | that output beside `page.py` |
| `beside_faults.py DUMP LIST` | the same with nine faults planted in `page.py` |
| `fuzz.py OUT N SEED` | in ROOT: N changed documents in the folder OUT, their names in `OUT.SEED.txt` |
| `evaluator.py EVALUATOR LIST DUMP N` | the evaluator beside `page.py` |
| `part.py FOLDER`, `part.lean` | the documents that the page forbids and the rules don't, and the proofs of that; the paths in `part.lean` are those of my machine |
| `same.lean` | the first form of check 10, `checks/Trees.lean` in patch 35 |
| `idle.lean` | in `reference/lean/E4-shelf`: two theorems say no more than their last line |
| `six.py TREE` | six planted faults |
