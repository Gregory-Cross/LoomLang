# Reproduction (author lane)

Use an isolated cloud directory containing the four public blobs at the repository paths in INPUT_BINDINGS.json and the delivery directory. The root acquired each named blob individually at the pinned Git commit and compared SHA-256 against Acer1's read-only check. The delivery script never executes repository source.

Frozen panel:
```sh
cd q0258/delivery
sha256sum -c PRE-RUN.sha256
flock /workspace/scratch/c972a23ff0da/queue-check.lock bash -c 'ulimit -v 1048576; python -B desk.py' > LOG.txt 2>&1
```

The original directory also contains `../public-inputs.json`, used solely for the four public file hash comparisons. Reproduction may use the identically structured INPUT_BINDINGS.json as that file.

Tool versions from commands: Python 3.12.16 (LOG.txt); git 2.56.1; sha256sum GNU coreutils 9.7; GNU bash 5.2.37(1)-release; flock util-linux 2.41.5. Git, sha256sum and bash used only for the bound blobs and command harness. All execution is bounded standard-library Python, one check at a time, under a 1 GiB virtual-memory ceiling. C compilation, native run, full test suite, other source, fault injection and performance stress were not used.
