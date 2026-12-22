# Command and run log

SOURCE: Separate cloud scratch, read-only technical inputs acquired by parent from exact public repository blob hashes. No local writes on acer1. Parent used `git init --bare -q <scratch>/source.git`, public Git fetch by the exact pinned commit identities, then `git --git-dir=<scratch>/source.git cat-file blob <commit>:<repo-relative-path>`. Verified SHA-256 before binding each file; no source imports executed. This was individual Git-blob acquisition, not a checked-out project/native build. Inputs listed in INPUT_BINDINGS.json.

Desk tooling: Python 3.12.16 (standard library only), flock util-linux 2.41.5, shell bash. No C tool invoked. Paths below are relative to this packet except the cloud shared serial-check lock used by the parent workflow.

Commands used for the frozen paper transcription:
```sh
sha256sum shift_bitwise.c.txt desk.py FREEZE.md > PRE-RUN.sha256
date -u --iso-8601=ns > START.utc
flock /workspace/scratch/c972a23ff0da/queue-check.lock bash -c 'ulimit -v 1048576; python -B desk.py' > DESK.json
```
Exit 0, completed at 2026-12-22T23:41:40,468757657+00:00, exact start marker in START.utc. 1 GiB virtual memory cap; one serial model run. No C or native library calls. No CAPPED run. No output beyond DESK.json and ordinary command status. Source-level loop assertions and Python oracle checked each case; actual totals are reported in DESK.json and REPORT.md.

Post-run digest check:
```sh
sha256sum -c PRE-RUN.sha256
```
All three OK. No changes made to the frozen C text, model, panel or its results after the run. Additional prose proof completed after run, no changed arithmetic model or repeated fitting.
