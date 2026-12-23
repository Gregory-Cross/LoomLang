# Executed author desk commands
All code was authored in this cloud delivery only. Each input acquired by git cat-file blob at the immutable named public commit, SHA-256 checked locally on Acer1 as recorded by root and independently in desk.py. No repo code imported/executed. Runtime: see Python version in LOG.txt; standard library only.
Initial freeze: sha256sum FREEZE.md desk.py > PRE-RUN.sha256; flock <shared author check lock> bash -c 'ulimit -v 1048576; python -B desk.py' > LOG.txt 2>&1. Preserved original PRE-RUN-INITIAL.sha256, MODEL-PRELIM.json and LOG-PRELIM.txt. (A single Python syntax-only py_compile earlier created own bytecode; it was removed from delivery and not part of packet.)
Final freeze: sha256sum FREEZE.md FREEZE-R1.md desk.py > PRE-RUN.sha256; sha256sum CONTROLS-FREEZE.md FREEZE-R1.md controls.py > CONTROLS-PRE-RUN.sha256. Serial 1 GiB runs:
    flock /workspace/scratch/c972a23ff0da/queue-check.lock bash -c 'ulimit -v 1048576; python -B desk.py' > LOG.txt 2>&1
    flock /workspace/scratch/c972a23ff0da/queue-check.lock bash -c 'ulimit -v 1048576; python -B controls.py' > CONTROLS-LOG.txt 2>&1
Both final commands exit 0. No caps reached, no exceptions or failed assertions. Initial and refined counts identical; source-directed change recorded in FREEZE-R1.md. No native or exact evaluator serialization.
