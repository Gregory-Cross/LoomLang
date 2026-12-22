# Commands (cloud scratch only, new author files)

SOURCE: Python 3.12.16. Acquisition by parent: exact pinned public blobs only, shallow fetch, independent SHA-256 per file; no imported old code. Test files created in this delivery, no existing repository edits. Serial lock and 1 GiB virtual-memory cap:

```sh
flock /workspace/scratch/c972a23ff0da/queue-check.lock bash -c 'ulimit -v 1048576; python -B check.py' > CHECK.log 2>&1
flock /workspace/scratch/c972a23ff0da/queue-check.lock bash -c 'ulimit -v 1048576; python -B tag_control.py' > TAG-CHECK.log
flock /workspace/scratch/c972a23ff0da/queue-check.lock bash -c 'ulimit -v 1048576; python -B audit.py' > AUDIT.log 2>&1
```

The first compares 2400+10+20 document pairs; the second four finite mathematical predicate controls; the third checks prior new results and 144 fresh sufficient-grant pairs. Finite fixed generator ranges; explicit machine step cap 100000; no cap reached. No old repository code, actual compiler, native program, installed reader, host fault or stress run. Program source and handwritten expected skeletons frozen in FREEZE.md before check; pure predicate and audit checks separately frozen. Source line measurements read files as text only, not executing them. Exact timestamps and SHA-256 obtained from UTC clock/commands. Integrated prose and audit table are post-run editorial synthesis, not pre-run freeze.
