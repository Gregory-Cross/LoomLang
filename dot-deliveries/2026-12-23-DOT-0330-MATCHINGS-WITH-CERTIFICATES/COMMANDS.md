# Commands and bounds (all actual runs on Linux by Dot)

In a scratch copy of this delivery, with public 0302 reference workshop evaluator at the path supplied by the runner, use Python 3.12.16; evaluator SHA c2712bb7b6997cb68345c4a4b0e1208b360543e348b70e640f46e50d9c57ffad. See the 0302 bound workshop package for source build and lock setup. This card rebuilds no repository source. Actual restored workshop toolchain OCaml 4.14.1 + Zarith 1.13/GMP 6.3.0, GCC 14.2, m4 1.4.19, Linux x86_64, exact base reference tree. Compatibility module for two List helpers from prior workshop only. No owner PC, installed or accepted run.

Before runs, verify staged input files listed by path/commit/hash in INPUT_BINDINGS.json. Original generator code and frozen expectations:
```sh
sha256sum -c PRE-MODEL.sha256
sha256sum -c NATIVE-FREEZE.sha256
sha256sum -c HOST-BOUNDARY-FREEZE.sha256
# In fresh scratch, regenerate model and starts (model predicts only, no native).
flock "$SHARED_LOCK" bash -c 'ulimit -v 1048576; python -B model-run.py'
# exact original model ledger concat verification:
cat MODEL-PREDICTIONS-*.jsonl | sha256sum
# Compare to MODEL-PREDICTIONS-WHOLE.sha256.
# For each replay phase choose a new output file; do not overwrite logs.
ulimit -v 1048576
python -B replay.py "$EVALUATOR" --lock "$SHARED_LOCK" --phase main --out fresh-main.jsonl
python -B replay.py "$EVALUATOR" --lock "$SHARED_LOCK" --phase scale --out fresh-scale.jsonl
flock "$SHARED_LOCK" python -B host-boundary.py
```

Runner counted document via evaluator arguments batch/start observer program-stdin byte-length, exact frozen UTF8 JSON + LF as stdin. Both observers main, ordinary scale. Main 200s active budget, scale 120s active, 30 sec per child, 128 MiB + one byte output guard each stdout/stderr, 1GiB virtual address space all checks, serial lock around each child plus decoding. Lock wait not active computation; physical timings depend on contention. Native checks may reach stream/time limits; preserve actual status, not a pass. Native tests use fully funded exact model pair; no shortfall or storage mutation claim. Script reproduces exact offer SHA; outputs may be large, so preserve raw stream hashes and lengths, small complete selected records and entry event excerpts if within 120KB. The exact input files shown in starts/ are examples; every other offer regenerated deterministically and its SHA checked. E3 draft naming and current old regular wire may differ; no qualification of future names.

Host-boundary test is a separate amendment, original renderer not altered. Its wrapper validates exact recursively constructed Python E3 values before interning. It is not a general untrusted source parser and does not broaden evaluator admission.

For the model regeneration command first use an **empty separate scratch directory** containing checker.py, fixtures.py and model-run.py, not the supplied starts directory. It writes a new unsplit MODEL-PREDICTIONS.jsonl, graph ledger and starts. For replay use a separate scratch copy of the frozen script/chunks and an empty/new records directory so saved excerpts are not overwritten. The original native-main exact ledger was split into seven row-preserving chunks; concatenate in lexical order and verify NATIVE-MAIN-WHOLE.sha256. Native-scale.jsonl marks unlaunched cases explicitly.
