# Tools of this delivery

Python 3.12 or later, OCaml 4.14 and gcc on Linux. `step.py` in the folder above uses `build.py` and `suites.py` on Linux; the others are for whoever repeats or changes something.

| File | What it does |
|---|---|
| `build.py TREE OUT regular\|probe` | one image, with the pins of the tree's own `run.py` on |
| `suites.py TREE IMAGE regular\|probe` | the 13 suites: records, and the probe's bound lines |
| `edits.py TREE N`, `repin.py OLD NEW`, `steps.sh TREE FROM TO` | the four changes as exact replacements, then the digests and tables of places; one commit each. The patches come from this, on main and on the seven operations |
| `package.py` | patches and `files.json` from three such trees |
| `images.sh TREE OUT BASE` | both images of every commit since BASE |
| `collect.py TREE`, `draw.py SEED COUNT STARTS`, `compare.py DOCUMENTS OLD NEW` | kept documents, drawn documents, old against new |
| `text_test.sh OLD NEW WORK` | the old writer of texts and numbers against the new one, function by function |
| `compiled.py TREE` | the kept test's programs as compiled programs, against the same table |
| `literals.py OLD NEW` | the digests in code that `check_pins.py` would have to account for |
| `stops.py DRAWN IMAGE COUNT` | every grant, and a stop at every paid event |
| `plant.py TREE WORK` | planted faults against the set, the suites and the kept test |
| `programs.py`, `measure.py` | programs of any size, their time and memory |
| `manifest.py`, `gate53.py` | the source gate on OCaml 5.3. It needs a folder `tc` with that compiler beside `tools`, laid out as the PC's distribution, and a `List` that has `filter_mapi`. It changes names of constructors in a copy of `guard_tree.ml` and nothing else |

`../kept` holds the kept test as `edits.py` takes it: the programs between `# words` and `# end of words` come with step 4.
