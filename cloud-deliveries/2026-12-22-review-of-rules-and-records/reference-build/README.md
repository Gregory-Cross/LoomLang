# The reference evaluator on Linux

SOURCE (run). The evaluator builds on Linux from the unchanged sources at commit 9485e685588adab3aa95dece386ba0d9df7aff95. `run.py` itself refuses anything but Windows, so `build_linux.py` takes only its staging (with its source locks) and calls a stock `ocamlopt` 5.5.2, built from the release tarball of the OCaml project. Older compilers fail: 4.14 lacks `List.find_index`, 5.2 lacks `List.filter_mapi`.

`run_suites.py` runs all 13 suites, 904 runs. The records are byte for byte those that `run.py` binds for the Windows image (SUITES.log). Planted fault: a build with `2 * m` in place of `2 * (m + 1)` in the price of add and sub differs on `b13` and `b13-author` and the script exits 1 (SUITES-PLANTED.log). No other suite notices this fault, `a3b` included.

`run_start.py` runs any start document by `program-stdin`.

NOT RUN: the probe image, `tools/source-gate`, any compiled program, Windows.

A second plant, the main reader's own run (SUITES-COMPARE-PLANT.log): `compare` answers order.1 (equal) when the left operand is wider. **All 13 suites, 904 runs, stay byte-identical.** `compiler/m2/editions/E3/prices/compare21-F.json` shows it (order.2 becomes order.1), but no suite of `run.py` runs that file.

A third plant (SUITES-NO-RESTART-PLANT.log): after a self call the matcher goes on from the rule chosen last instead of rule 0. **All 13 suites stay byte-identical again.** `main-reader/jump_check.py` (start x8), `0230/cases.py` (jump-earlier-head) and `0237/EXTRA-STARTS.json` (X8) each show it. The plant's text is in `0237/plants.py`.
