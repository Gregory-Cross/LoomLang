# Reproduction
Public exact blobs were acquired by parent using shallow fetch at each named commit, git cat-file and SHA-256 verified; no additional files were read. Technical review was read-only; its code was not executed. Public-only INPUT_BINDINGS carries the listed exact paths and commits.
In delivery/:
- sha256sum FREEZE.md bounded.py > BEFORE-RUN.sha256
- python -B --version
- flock /workspace/scratch/c972a23ff0da/queue-check.lock bash -c 'ulimit -v 1048576; python -B bounded.py'
- sha256sum phase_counts.py > PHASE-SCRIPT.sha256
- flock /workspace/scratch/c972a23ff0da/queue-check.lock bash -c 'ulimit -v 1048576; python -B phase_counts.py'
- sha256sum -c BEFORE-RUN.sha256; sha256sum -c PHASE-SCRIPT.sha256
CHECK.log has UTC and exit codes. TABLES.md renders the six COUNTS files; FORECAST.md follows checked PHASE-CHECKS.json. No native execution, no t10 execution, no old script run.
