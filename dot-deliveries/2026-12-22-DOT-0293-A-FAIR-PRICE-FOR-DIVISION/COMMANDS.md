# Replay

SOURCE bytes: use the public LoomLang base pinned in INPUT_BINDINGS.json; read only the named blobs with `git show <commit>:<path>`, compare each raw byte SHA-256 before relying on it. Keep original source and model outputs separate. No build or installation.

The independent model and audit ran once each, serially, with a shared exclusive flock and a virtual-memory limit of 1,048,576 KiB, in a fresh scratch directory made for this card:

```sh
# from a fresh scratch directory containing copies of the delivered scripts
flock "$SHARED_QUEUE_CHECK_LOCK" bash -c 'ulimit -v 1048576; python -B check.py' >RUN.log
flock "$SHARED_QUEUE_CHECK_LOCK" bash -c 'ulimit -v 1048576; python -B audit.py' >AUDIT.log
```

Supply the shared lock path for the execution environment; don't run in the published delivery folder or with concurrent check scripts. check.py writes the width ledger, phase cases and aggregate results. audit.py verifies all width formulas and endpoint subtraction maxima, phases and bindings of expected charges independently from arithmetic, then splits the width ledger into four contiguous exact chunks for transport. Check their concatenation against AUDIT.log. All logs and data refer to the frozen model, not actual Loom execution. The 60M reference-action cap was set in FREEZE.md before the first model run, and the aggregate is 46,826,790. No compiler, native code, or historical 30-case input was executed.
