# Tools of this review

Python 3.12, OCaml 4.14.1 and 5.5.2 on Linux. `SCRATCH` stands for a folder of your own: `tr/` holds one checkout per step (`t0` main to `t4`, `e0` edition 4 to `e4`), `im/` the images `TREE-regular|probe-55|414`, `tc55/r` the unpacked package `ocaml_linux-64-5.5.2-h022e319_3.conda` of conda-forge (SHA-256 `0d17a807…04f9b6`), `gt/ocaml/bin` links to its programs under the names that the gate expects (`ocaml.exe` and so on), `ev/` and `e4/` the two deliveries.

| File | What it does |
|---|---|
| `bld.py` | builds one image with the pins of its own `run.py` on |
| `gen.py`, `cmp.py` | the generator of drawn starts, and old against new |
| `far.py` | inputs at the limits: `results/limits.txt` |
| `speed.py`, `far_docs.py`, `coll.ml` | times and memory; names that all fall into one bucket |
| `gate.py` | the source gate, unchanged, with OCaml 5.5.2 |
| `all.sh` | kept test, sets of editions 3 and 4, the 13 suites |
| `plant.py` | the fifteen planted faults |
| `controls.sh` | controls of the changed `step.py` |
