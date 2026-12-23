# Commands and bound
Python and Git versions in TOOLS.txt. Sources acquired as individual public Git blobs at bound commits; worker independently verified all 20 bytes' SHA-256. Reproduce in scratch copy of delivery, one serial check at a time:
    ulimit -v 1048576
    python -B model.py
    python -B checker.py
    python -B faults.py
Author runs used shared serialization lock. RUN.log successful counts; FIRST.log initial syntax correction before any model output. No compiler/native/real fault or stress run.
