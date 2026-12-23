# The checks

They need Linux, gcc, mingw, OCaml 4.14 and Python 3.13. `BUILD` and `BOTH` are `checks/build.py` of `cloud-2026-12-23-seven-in-todays-evaluator` and the folder `checks` of `cloud-2026-12-23-review-of-compiled-seven`; `LOOM_TREE` is a tree with the five patches, `LOOM_EVALUATOR` its evaluator, `LOOM_WORK` a scratch folder with `objects` and `images`.

| Command | Question | Result |
|---|---|---|
| `rehearse.py INSTALL.md \| bash -e` | do the page's commands work in a fresh clone? | rehearsal.txt |
| `faults.py TREE WORK` | twelve planted faults | faults.txt |
| `steps.sh TREE WORK` | the quick tests after each step alone | steps.txt |
| `oldnew.py REPO OLD NEW` | every start that main keeps, old evaluator against new | edition-3.txt |
| `fifty.py`, `guard5.py`, `deep4.py` | the start of point 2; depth-review's patch 5 on real stops; deep runs of a4-pair | the-set.txt, nest.txt |
| `reader.py TREE WORK PATCHES`, `nest.py` | are depth-review's patches 6 and 4 needed? | reader.txt, nest.txt |
| `mingw.py TREE WORK` | every C file through mingw | mingw.txt |
| `offsets.py CLONE PATCH..` | which hunks land elsewhere, and is their text unique? | offsets.txt |
| `keep_ends.py` | makes `a4_ends.json` from the evaluator's own stream | |
| `pack.py TREE BASE OUT` | makes the patches and the digests | |
