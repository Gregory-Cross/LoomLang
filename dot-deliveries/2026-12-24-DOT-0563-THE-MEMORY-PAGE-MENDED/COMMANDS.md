Python 3.12.16; Lean 4.34.0 x86_64 Linux release commit 293d5d0c0c3f3dded4688b3ccd6a33939ac5102b. Run on Linux by Dot, no native E4-live evaluator built. Run from this directory under single shared heavy slot and 4GiB virtual memory cap (ulimit -v 4194304), timeout120s:
- python -B panel.py .
- python -B mutants.py
- python -B hand.py
- lean -j1 -s4096 Plateau.lean
Each output in named log. Frozen files/hash records retained. PAGE-FREEZE binds PAGE-READER pre-clarification hash (renamed archived copy); PAGE-FINAL binds final.
