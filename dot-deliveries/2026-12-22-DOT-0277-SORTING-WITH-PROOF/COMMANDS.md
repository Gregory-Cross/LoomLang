# Reproducibility, source binding and scope
All executed in the cloud scratch packet. Files under inputs are the parent's SHA-bound public blobs, named in INPUT_BINDINGS.json. Obtain exact original source bytes at each listed public commit and path, not reference to moving main. For all ordinary model checks, run from delivery directory, where inputs are one directory above it. Use separate scratch, one check at a time, under 1024 MiB virtual-memory bound; parent used a shared serial lock for author checks. The portable commands below omit the private path of that lock; the runs used the same bound and lock. 
    ulimit -v 1048576
    python -B starts.py
    python -B cost_model.py
    python -B verify_starts.py
    python -B supplemental.py
Logs AST.log, PANEL.log, STATIC.log, SUPPLEMENT.log are unchanged stdout for those commands (stderr combined). Each Python program uses only standard library. No actual Loom invocation; no install or native build. No materialized length10000 input; formula recurrences use integer counts only. The files are candidate start documents intended for independent later reader/evaluator. INPUT_BINDINGS.json contains only public source paths, exact digests and full commit IDs. OUTPUT_BINDINGS.json last binds every delivery file except itself. Source bytes preserved as acquired.
Python 3.12.16
