# Commands (source-only author evidence)

SOURCE acquisition was by individual exact public Git blobs at the pinned commit, with 42 local/source digest matches recorded in INPUT_BINDINGS.json. No source imports or native code execution.
From the card's cloud scratch parent, the last finite author check was serial and held the shared check lock; the 1 GiB virtual-memory cap was set before Python execution.

```sh
# shared lock held for the following serial commands
ulimit -v 1048576
python -B delivery/model.py > delivery/MODEL-LOG.txt
python -B delivery/atoms.py > delivery/ATOMS-LOG.txt
python -B delivery/schemas.py > delivery/SCHEMAS-LOG.txt
python -B delivery/estimate.py > delivery/ESTIMATE.txt
python -B delivery/verify.py > delivery/VERIFY-LOG.txt
```

Python 3.12.16 (main, Dec 8 2026, 22:30:23, Clang 23.1.3). No compiler version is claimed, since no C/OCaml/Lean tool was called. All checks bounded to tiny panel plus static source and mathematical arithmetic. No source files edited; no controls or faults attempted on a real system. PRE-RUN.sha256 binds the author freeze/implementation before the final serial run; original FREEZE.md and the scoped correction remain. The shell formatting attempt to relabel the static fprintf format initially had a Python quoting error before any changed scanner file was written; corrected and reran all checks serially and successfully with fail-fast shell. START.utc and END.utc give command-sourced times. 
