# Replay commands

Input SHA-256: computed over six staged public Git blobs with Python hashlib.sha256 before reading. Each matches INPUT_BINDINGS.json.
Model replay from delivery directory, under the shared queue lock, a 1 GiB virtual-memory limit and Python without bytecode: `flock <shared-queue-lock> bash -c 'ulimit -v 1048576; python -B model.py > RUN.log'`. The lock belongs to coordinator's scratch and is not a public path. Nothing native executed. EXIT 0. See FREEZE.md and RUN.log. SYMBOLIC-COUNTS.json is arithmetic only; AVL heights by minimum-node recurrence S(0)=0, S(1)=1, S(h)=1+S(h-1)+S(h-2), insertion ceiling sum_{i=0}^{n-1} max{h:S(h)<=i}; mergesort bound n*ceil(log2(n))-2^ceil(log2(n))+1. No large data generation.
