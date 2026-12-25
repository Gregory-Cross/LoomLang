# Caps for programs 10, 23 and 25

| Program | Verdict |
|---|---|
| **10**, Pell, edition 4 | **GO with a named change, made here:** a tighter cap. For d = 109 it is 3.4 times the price, as delivered 8766 times |
| **23**, refutations | **GO.** The delivered cap; new is a statement that leaves nobody a width to choose. 2.7 times the price on the map |
| **25**, never negative | **GO with a named change, made here:** a tighter cap, 3.8 times the price for a² + b² + c², as delivered 216 times. The later delivery `dot/0699` stands at 39 times, its short form at 233: **not taken** |
| `run.py --cap`, the pages | **GO** |

Five patches, 41 to 45, on main `e4a12b5d`. They change no program, no price, no decided line and no allowance.

## Still open

1. **For the owner: the question in [OWNER.md](OWNER.md).**
2. **Windows: NOT RUN**, all of it, nor PowerShell, nor `check_pins.py` itself: on Linux I ran its accounting with stand-ins, 0 unknown.
3. No person has read the 5,000 lines of new proof, and nobody but me my own changes to them. Lean has checked them; the statements stand in `checks/Audit.lean`.
4. Not covered by a theorem: in 10 a row without exactly three numbers (`--cap` says so), start documents written by hand, and the two programs of 10 for edition 3.
5. The last mends of three phrases on the pages of 23 and 25 went to no new reader.

## What was run

SOURCE, Linux, four processors, 15 GB, Lean 4.34.0. Raw: [results](results), the joined tree in [results/tree.txt](results/tree.txt).

| | Result |
|---|---|
| all proofs built from nothing | 370 jobs, no warning, 595 s |
| the shelf's own check | 175 statements, 0 moved; 313 files, 13,726 proofs, Lean's three axioms at most |
| seven planted faults in the proofs | 7 of 7 seen |
| at exactly the cap, right, wrong, tiny, large | 240 of 240 runs right; with the price less 1, 480 of 480 stop |
| `run.py`, my script and Lean on 360 questions | 0 differ; a changed number is seen |
| `examples/run_test.py` | 0 wrong after each patch; five planted faults seen |
| the visitor pages, `check_pages.py` | 755 as printed, 0 not; two planted faults seen |
| six lay readers, all language models | six times exactly the number of `--cap` |
| the install steps in a new clone, and back | the trees that the page names; back, the old one |

**One fault of my own, mended:** in patch 41 a planted fault lacked an entry. `check.py --faults` for the whole list would have broken off there. It showed only when I ran the faults by name. After the mend I ran that fault; such a run begins with the whole check of the proofs, which passed. The other rows of the table ran before the mend, which changed that one line; the install steps and `run_test.py` ran again after it.

**NOT RUN:** the shelf's other 119 planted faults; the checks of `E3`, `E3-shelf` and `E4` by themselves, which no patch touches; the proof of `dot/0699`, since nothing of it is used.

## Where things are

| Task | File |
|---|---|
| 1, my own caps | [01-BEFORE.md](01-BEFORE.md) |
| 2, 5, the statements, and 0699 beside them | [02-STATEMENTS.md](02-STATEMENTS.md) |
| 3, 4, the runs and the tighter caps | [03-CAPS.md](03-CAPS.md) |
| 6, the tool | patch 44 |
| 7, words and readers | [04-WORDS.md](04-WORDS.md), patch 45 |
| 8 | [patches](patches), [INSTALL.md](INSTALL.md), [OWNER.md](OWNER.md) |

Written 2026-12-25T06:37:39Z.

Lessons: a planted fault counts only once it has run by the program that keeps it; one of seven here had never run there, and a list that breaks off at entry 84 of 126 hides all that follow.
New ideas: PROPOSED (1) let `check.py` look at the form of its whole list of faults before the first one, in every proof folder (reference/lean/*/checks) · (2) in the cap of 25 take the greatest number that the exponents really make in place of tⁿ − 1, as `dot/0699` does: a third less for a² + b² + c² (Shelf4/Squares/Cap) · (3) let `--cap` print the proved allowances of 16, 17 and 21 too (examples/run.py)
