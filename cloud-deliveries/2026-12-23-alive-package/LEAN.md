# The limit in the Lean text

**Yes, it can be an addition: four new files, 661 lines, and every old file and theorem stays** (`lean/Alive/`). Written by a subagent; I read the definitions and theorems, built them from a fresh copy of 4f07c55 (Lean 4.34.0), and saw a planted fault (a case of 3 cells) break the build. No `sorry`, only Lean's own axioms. PROPOSED.

- **In place it would be dear.** L inside the step function touches `Axis`, `Refusal`, `End`, `Config`, `pay`, `step` in `Run.lean` and their named twins in `Names/`. Of 506 theorems 220 rest on `pay` and 226 on `End`. Some would no longer be true as they stand (INFERENCE), such as `larger_allowance` and `finishes_iff_covers`: W and C are used up along a run, L is a maximum.
- **As an addition** a list of open calls is carried beside the old state and looks at each old step without steering it. A state alone doesn't give A: it doesn't show where one open call ends, and it forgets the parameters that rules hide.
- **Proved** for edition 3: each event asks for just the shallow size of what it forms (`plan_cells`); values alone never exceed C (`values_within_construction`); with L at the largest A+g or above the run is the old run (`limit_enough`); below, it ends at the first check that L doesn't cover, in a state of the old run (`limit_short`, `limit_one_less`). That is A-f.1 of the page at fixed W and C.
- **Not proved:** that the counting says what the page says. For that there is reading, the page's old examples computed by the kernel, and a comparison with my counter: 524 runs, 7,001 checks, no difference (`results/lean.txt`; the two longest runs of the shelf NOT RUN). Also open: A-f.2, "A never grows between events", the bound, the record, the list.
- **To install:** one more line in `LoomE3.lean`, `import LoomE3.Alive.Examples`, and the folder `Alive` in `LoomE3/`. The subagent ran the repository's `build.py`, `quotes.py`, `pins.py` and `compare.py` with it: all pass. I didn't repeat those. Comments in the files name the page before its repair.
- **For the edition with the seven operations** `plan_cells` must speak of the sum over three values in a division. NOT TRIED. Another answer to question 1 or 2 changes `openCells`, `growthOf` or `ownersOf` in `Count.lean`; `Limit.lean` should stay.

More, with places in the files: [lean/FINDINGS.md](lean/FINDINGS.md).
