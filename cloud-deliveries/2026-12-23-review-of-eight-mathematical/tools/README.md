# Tools of this review

SOURCE. `e3.py` is an evaluator for edition 3 written by the reviewer from `EDITION.md` (sections b to d), without the authors' code. It gives the ending, the value, work, construction and the number of paid events. It doesn't check admission. `native()` in the same file asks the reference evaluator.

`fuzz.py SEED N` draws random programs and inputs and compares both. SOURCE, run on Linux: 4 seeds, 10,000 programs, 10,000 agree in ending, value, both prices and number of events: 7,654 results, 1,226 failures of rules, 587 stops for work, 533 stops for construction. Planted fault (subtraction 2 work too cheap): noticed at once.

The reference evaluator was built from commit 49c09ddd with the script `reference/ocaml/linux-quickstart.py` out of `newcomers.patch` (branch claude/cloud-2026-12-23-pages-for-newcomers). Its 13 suites, 904 runs, gave the recorded fingerprints. Set `LOOM_EVAL` to the path of the binary.

`restore.py` unpacks the authors' archives and checks their SHA-256.
