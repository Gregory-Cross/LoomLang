SOURCE boundary: fetch public blobs at pins in INPUT_BINDINGS.json, verify SHA-256 independently against card table. No repository other than those named was read. Run in scratch using Python standard library. Each command serialized one at a time using one shared advisory lock, ulimit -v 1048576 (KiB), Python -B to suppress pyc. Example from directory containing delivery/, inputs/, public-inputs.json: take the common shared lock, then in its protected shell execute:
    ulimit -v 1048576
    python -B delivery/make_documents.py
    python -B delivery/replay.py
    python -B delivery/detail_audit.py
    python -B delivery/shape_audit.py
Separate processes were used sequentially, not simultaneous. No actual evaluator, reader, compiler or native commands were run. The first replay seal hashes initial models (ledger_b_frozen.py and replay_frozen.py preserve exact initial contents). refine.py records evidence augmentation, not a recipe required to rerun the final version. Do not rerun refine.py on the final script. Source extraction/hash log already preserved. Commands are normalized without host-private absolute paths. The model limits scope to 12 starts, ≤1000 priced/structural steps per start and ≤12 activations; small integer values and finite authored trees. No bound hit. These are not host qualification or a proof of universal memory bounds.
Python 3.12.16
