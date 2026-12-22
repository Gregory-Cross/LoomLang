# Commands and execution boundary

Separate cloud scratch delivery folder. Parent acquired each listed public blob from its pinned public commit with Git cat-file and verified SHA-256 on both read-only source and cloud copy. This worker rehashed all sixteen exact supplied blobs against public-inputs.json; INPUT_BINDINGS.json copies public-only bindings. No other source opened, no old scripts executed, no native build or network call from this worker.

Before primary evaluation:
    sha256sum FREEZE.md panel.py model.py contrasts.py run_panel.py > BEFORE-RUN.sha256

One syntax-only preliminary parse of panel.py before freeze detected missing parenthesis; corrected before primary computation. No panel run from initial source.

Primary actual command from delivery:
    flock ../../queue-check.lock bash -c 'ulimit -v 1048576; python -B run_panel.py' > CHECK.log 2>&1

The lock was addressed by its absolute cloud scratch path; relative path displayed here names the same file. One serial check at a time, 1 GiB virtual memory ceiling, exact arithmetic, stdlib. Fixed bounds in FREEZE.md. Primary stdout CHECK.log.

Separately frozen post-panel audit:
    sha256sum audit.py AUDIT-FREEZE.md > BEFORE-AUDIT.sha256
    flock ../../queue-check.lock bash -c 'ulimit -v 1048576; python -B audit.py' > AUDIT.log 2>&1
    sha256sum -c BEFORE-RUN.sha256

Audit emitted paper starts, independently recomputed finite ledger predicates (not another evaluator), compacted RECORDS.json without changing JSON content.
Python 3.12.16
