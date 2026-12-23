# Replay

Public input scratch must reproduce exact INPUT_BINDINGS.json, as `../public-inputs.json`, and its twenty listed source byte files under `../inputs/` at their declared relative paths. The packet contains all candidate documents and desk models; it does not include source copies.

Actual environment: Python 3.12.16, Git 2.56.1. Generation and both mathematical models used standard-library Python without installing anything. Production run was serialized under the shared queue check lock, with a 1024 MiB virtual address bound. Each model was bounded (500 sites, 5000 continuation tasks respectively); no cap was reached. Zero failed benchmark runs.

From this directory in a disposable scratch copy (one check at a time, under the shared lock):
```sh
python -B generate.py
sha256sum -c FREEZE-SEAL.txt
(ulimit -v 1048576; python -B run.py) > RUN.log 2>&1
```
The generator writes deterministic STARTS.jsonl and INDEX.json; model runner verifies input hashes, compares two complete normalizations and records ANSWERS.jsonl, CONTROLS.jsonl and RESULTS.json. Preserve the delivered packet; replay in a copy. No access to the reference executable, installed compiler, native toolchain or other source is needed for this desk replay, and none was used.
