# From nothing, axioms, planted faults

Written 2026-12-25T00:24:39Z. SOURCE, run here: Lean 4.34.0, Linux, 4 cores, 15 GB. Base: main 9100b7f1, patches 1 to 12.

| | edition 4 as in text-theorem-five | edition 4 as delivered here |
|---|---|---|
| Build from nothing | no warning, 2 min | no warning, 4 min, from [e4/E4-text.patch](e4/E4-text.patch) on a fresh clone ([runs/fresh.txt](runs/fresh.txt)) |
| Audit, theorems on Lean's three axioms at most | passed, 768 by its own report | passed, **1,073** |
| `leanchecker` | passed, 15 files ([runs/checked-five.txt](runs/checked-five.txt)) | passed, 20 files |
| Texts through the kernel | 16 | 18 |

**Planted faults**

| | noticed where due |
|---|---|
| Edition 3 with weaker suppositions: the 35 that text-theorem-five hadn't repeated | **35 of 35** ([runs/faults3.txt](runs/faults3.txt)). With its 8 that is all 43 |
| Edition 4 as delivered here: the 28 of before and 15 for rules | **43 of 43**, two of them only when run alone ([runs/faults4.txt](runs/faults4.txt)) |
| Begin of a run and digest | **19 of 19** ([runs/faults-new.txt](runs/faults-new.txt)) |

**Memory.** Two texts that are wrong in a driver (faults 4 and 8) took the kernel more than 14 GB beside another job, and broke off. That counts as "not as due", and rightly so; compiled Lean refuses the first in a moment, and alone both are refused by the kernel. `leanchecker` on all files at once needs more than 15 GB; one after another it takes four minutes.

Two of my own faults for rules were aimed badly at first (one stopped at an unused name, one only at a hint of the linter); I changed and repeated them. A first run of my faults wrote into one log from two processes; I threw it away and ran all 43 again on the final files.

NOT RUN: Windows; the pinned compiler; `check.py` in one go as it stands (its parts were run one by one).
