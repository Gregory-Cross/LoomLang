# Reproduction

Named public Git blobs pinned by INPUT_BINDINGS.json, all 11 rechecked before use. No unlisted source/code. In a writable scratch copy, one model at a time under 1,024 MiB virtual-memory limit:

    ulimit -v 1048576
    python -B model.py > MODEL.log 2>&1
    python -B supplement.py > SUPPLEMENT.log 2>&1

Author serialized runs using a shared lock; no private scratch path in public commands. First model stopped at n=2 due to a root-mask oracle initialization error; corrected that before the final frozen panel. Retained first log with relative path redaction. Separate supplement frozen before execution. No actual E3/compiler, native workload or real fault injection.
Python 3.12.16
git version 2.56.1
