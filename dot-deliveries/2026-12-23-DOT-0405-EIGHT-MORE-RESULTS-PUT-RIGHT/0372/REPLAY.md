# Exact author-model replay of the corrected folder

Start in this folder, Python 3, 1GiB virtual-memory bound, ≤60s visitor/reader, ≤120s archival panel, selected scale and TTT, ≤100s all scale probes. No installed tools required. Verify OUTPUT_BINDINGS.json, then:
```sh
(ulimit -v 1048576; timeout 60 python -B replay-model.py VISITOR-INPUTS.jsonl)
(ulimit -v 1048576; timeout 60 python -B reader-model-replay.py .)
```
The first command is the PAGE.md command (executed with identical outputs). Second compares captured historically independent reader results and then plants one branch redirect in memory; it does not write PROGRAM.json.
The old scripts checker.py, fixtures.py, model.py, native.py, scale.py are preserved from the original author folder, but their exact transitive 0359 utilities were not supplied to this card. Their commands are historical only (ORIGINAL-REPLAY.md). The complete exact archived panel data are in ARCHIVE.json plus archive/ chunks. After reading archive.py, restore to new scratch with `python -B archive.py unpack . restored`; then run:
```sh
(ulimit -v 1048576; timeout 120 python -B replay-model.py restored/PREDICTIONS.jsonl)
(ulimit -v 1048576; timeout 120 python -B replay-model.py restored/TTT-PREDICTIONS.jsonl)
(ulimit -v 1048576; timeout 120 python -B replay-model.py restored/SCALE-NATIVE.jsonl)
(ulimit -v 1048576; timeout 100 python -B scale-probe-model-replay.py .)
```
This authored replay reads preserved resolved graph, literal pool and exact fixture data. Tariff/site step logic extracted from bound 0376 checker.py with generic offered admission selector. No native source read or execution. Current base dcb7e1195994d6e46c964d49a40f652890a6df68 does not match 0302 manifest: 16/19 source entries match, run.py, driver.ml, program.ml do not. Source gate cannot be claimed by using the historical binary. Model logs are not public capture replay, installed/Windows evidence, admission parser evidence, or independent review. The measured reviewer closure for the full board is reported as historical peer evidence, not rerun or old-model cap override.
