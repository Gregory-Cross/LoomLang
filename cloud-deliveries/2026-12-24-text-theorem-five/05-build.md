# From nothing, axioms, planted faults

Written 2026-12-24T22:24:02Z. SOURCE, run here: Lean 4.34.0 (commit 293d5d0c), Linux, 4 cores, 16 GB.

| | text-theorem-four, as delivered | edition 3 with weaker suppositions | edition 4 |
|---|---|---|---|
| Tree | 8ba9ad83 with its patch | 8ba9ad83 with [e3/E3-text.patch](e3/E3-text.patch) | 8ba9ad83, the eight patches of guard-exit, [e4/E4-text.patch](e4/E4-text.patch) |
| Build from nothing | no warning, 2 min 15 s | no warning | no warning |
| Audit | passed | passed | passed |
| `leanchecker` over the compiled files | passed | passed | passed |
| Theorems, on Lean's three axioms at most | 700 | 700 | 768 |
| Texts through the kernel | 14 | 14 | 16 |
| Planted changes noticed where they are due | **43 of 43** | 8 of the 8 that I repeated; the other 35: NOT RUN | **28 of 28** |

Logs: [runs/](runs).

**Memory.** In my first round one of the 43 and two of the 28 broke off for lack of memory and were noticed when repeated alone. A text that is *wrong* costs the kernel more than a right one: one took 9.2 GB. So a fault run needs 16 GB for itself. In the new `check.py` a planted fault builds only the file that is due, and that of edition 4 builds the texts one after another.

**Two of my own 28 were aimed badly** (one stopped the build at an unused name, one at the shape of a condition). I changed the two entries and ran them again.

NOT RUN: Windows; the pinned compiler; the images of edition 4 with clang against the frozen records.
