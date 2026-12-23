# Exact author-model replay of the corrected folder

Python 3 from this folder, Linux 1GiB virtual-memory bound, ≤60s visitor/reader, ≤120s panel/selected scale, ≤100s scale probes. Verify OUTPUT_BINDINGS.json. Copy:
```sh
(ulimit -v 1048576; timeout 60 python -B replay-model.py VISITOR-INPUTS.jsonl)
(ulimit -v 1048576; timeout 60 python -B reader-model-replay.py .)
```
First command is PAGE.md (executed, identical outputs); second compares original reader results and a single in-memory planted mutation, not an edit to PROGRAM.json.
The original exact archived evidence is in ARCHIVE.json and archive/ chunks. Read archive.py, restore in fresh scratch `python -B archive.py unpack . restored` (does not overwrite originals).
```sh
(ulimit -v 1048576; timeout 120 python -B replay-model.py restored/PREDICTIONS.jsonl)
(ulimit -v 1048576; timeout 120 python -B replay-model.py SCALE-NATIVE.jsonl)
(ulimit -v 1048576; timeout 100 python -B scale-probe-model-replay.py .)
```
This replay extracts the exact existing site-meter logic from the bound 0376 checker.py with general offered-input selection; it interprets unchanged PROGRAM.json. No native execution. The original 0361 library source that would rebuild the graph is not bound by 0405. ORIGINAL-REPLAY.md is retained historical provenance rather than an executable current procedure. Current base dcb7e1195994d6e46c964d49a40f652890a6df68 differs in run.py, driver.ml, program.ml against 0302 exact dependency lock (16/19 matches); no use of old binary as today's evaluator. Results are author-model checks, not independent evaluator conformance, canonical output, admission parser or Windows evidence.
