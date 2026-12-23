# Replay

Input acquisition: exact individual public Git blobs at stated full commits, size/digest verification per INPUT_BINDINGS.json. Author independently read/rehashed all 12 acquired files.
For each check, in a scratch copy of the delivery directory with named inputs available as siblings, run:
    ulimit -v 1048576
    python -B model.py
    python -B audit.py
The actual runs were serialized using a shared scratch lock (flock), one process at a time. RUN.log and AUDIT.log are the exact model/audit outputs. Fixed bounded cases frozen before the run. No native/compiler/Lean execution.
