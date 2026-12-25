# Trials on the real runtime

The scripts stand on `lab.py`, `two.py`, `trial.c` and `trial.h` of text-theorem-six (`trial/`), beside links `e3` and `e4` to a tree of main with the folder patch, with `e4run` and `textcheck4` built, the shim of `compiler/m2/editions/E3/tests/linux`, gcc and clang.

| | |
|---|---|
| `joint.py` | real images beside `e4run` and beside `textcheck4 --begins` |
| `j1.py N`, `j2r.py`, `j3.py`, `prof.py SEED N` | plans with short allowances; odd starts; odd programs; random programs (made by `j4.py`) |
| `states.py K` | the whole state after each call |
| `plant.py K` | the planted faults, in three parts |
| `fail.py`, `fail.c` | refused requests for storage |
| `san.py K N` | sanitizers, gcc -O3, clang -O2 |
| `names.py` | names that the emitter doesn't write |
