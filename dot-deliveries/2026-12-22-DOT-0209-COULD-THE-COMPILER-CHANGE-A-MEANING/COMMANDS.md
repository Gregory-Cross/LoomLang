# Commands and limits

Read-only source acquisition performed by parent from the exact public Git commit in a separate bare scratch repo. No existing repository files edited. For each named public input, Git blob extraction and SHA-256 compared against the sealed input list before use. No imports or execution of repository code. Source inspection: `nl -ba <listed file> | sed -n '<interval>p'`, `grep -nE ... <listed file>`, `wc -l <listed file>`. The frozen input list in this delivery contains public paths/digests only.

Check commands (from this delivery directory, one serial check at a time):

```sh
flock <queue-check.lock> bash -c 'ulimit -v 1048576; python -B model.py' > MODEL-RESULTS.json
flock <queue-check.lock> bash -c 'ulimit -v 1048576; python -B hand_controls.py' > HAND-CONTROLS.log
```

Both exited 0. The lock is the common queue check lock in cloud scratch. The finite generator caps at 100,000 attempted random roots per profile, with 512 distinct programs; mismatch cap 16 (both primary and supplementary checks had zero mismatches). Program depth bounded by 4 ordinary generator levels, fixed nonrecursive auxiliary definitions; eight grants. Output records are analyzed in-memory, per-start canonical digest retained. The executable uses only standard library and imports its own model in the supplementary controls. No external compiler run, no native build, no frozen fixture or held-out runs, no altered sources/unsafe diagnostic construction.

Tools recorded by commands:
Python 3.12.16
git version 2.56.1
