# Commands and scope

SOURCE / executed: initial Git acquisition by the root Dot used a bare repository, exact pinned commit and literal named blobs (no source import or execution); the three matched digests are in INPUT_BINDINGS.json. The code below is new standard-library Python only. The lock is whichever shared serial queue-check lock the cloud workspace uses (the root held other tasks to the same single-check rule). No native work was performed.

Commands from card scratch (public paths inside card only; substitute the shared lock for CHECK_LOCK):

```sh
(cd delivery && date -u +%Y-%m-%dT%H:%M:%S.%NZ > START.utc)
(cd delivery && sha256sum FREEZE.md sample.py > PRE-RUN.sha256)
flock "$CHECK_LOCK" bash -c 'ulimit -v 1048576; python -B delivery/sample.py' > delivery/LOG.txt
flock "$CHECK_LOCK" bash -c 'ulimit -v 1048576; python -B delivery/render.py' >> delivery/LOG.txt
(cd delivery && sha256sum -c PRE-RUN.sha256)
```

The scripts were run under the 1 GiB virtual-memory ceiling, one finite check at a time. Python 3.12.16 (exact build in LOG.txt). All reviewer judgments, definitions and examples are the authored inputs in the three TSV files and EXTRA.md. The sampled line text is immutable public source (SAMPLES.json). No runtime, compiler, solver, installed evaluator, or unlisted source was opened/executed. Commands using read-only grep/sed/head/nl inspected only the same named blobs and the delivery's own files. The root independently rechecked the sample address generation. The final report generator was rerun after editorial adjustments to definitions (no change of frozen heads or chosen samples).

NOT RUN: independent reviewer sampling or any native Loom execution. This card is a completed bounded reading task, not a compiler qualification.
