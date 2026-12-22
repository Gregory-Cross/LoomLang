# Reproduction (cloud scratch only)

Input hash verification: all named public inputs, no private owner material. See INPUT_BINDINGS.json and RECHECK.log.
Before-run digest in BEFORE-RUN.sha256 binds FREEZE.md and desk.py. The parent agent handles repository publication.

In an isolated scratch copy of the delivery, run:
```sh
sha256sum -c BEFORE-RUN.sha256
flock /workspace/scratch/c972a23ff0da/queue-check.lock bash -c 'ulimit -v 1048576; python -B desk.py'
```
Model rewrites its generated COUNTS, SUMMARY, STARTS and RECORDS-*.jsonl within the current directory. It executes no source repository program and produces normalized records. CHECK.log was captured from the successful original run. Generous-grant calibration runs are audited but not included in the recorded 119 exact/one-short variants. 378 is total priced attempts, not paid events. A record's committed events are those with non-null ordinal. All original exact-funding predictions are reproducible; no actual compiler/runtime tests or installed record decoding were attempted.
