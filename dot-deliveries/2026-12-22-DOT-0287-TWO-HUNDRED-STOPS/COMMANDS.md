# Reproduction
Python standard library, versions in TOOLS.txt. With the exact listed staged public inputs in adjacent inputs/ and public-inputs.json, run in scratch, one process at a time, under a 1 GiB virtual-memory limit:
    ulimit -v 1048576
    python -B run.py
    python -B audit.py
run.py rechecks all inputs/earlier document-index rows, constructs frozen candidates and compares both models. audit.py checks indexed source order, terminal arithmetic/prefix reconstruction and B08 cuts. Cap 500 paid events per full donor, 120000 combined modeled rows, 220 docs; not reached. RUN-FIRST.log retained; only serialization order corrected before rerun. No actual compiler/native/host fault.
