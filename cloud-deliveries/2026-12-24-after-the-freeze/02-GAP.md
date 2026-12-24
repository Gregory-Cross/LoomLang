# Two gaps in the checks of the proofs

SOURCE, run here with Lean 4.34.0, unless marked.

**The gap that drawer-and-guard found is there, in E3 and in E4, but not in the form that was feared. A second one, simpler, came out while my cure was read. Both are closed. Nothing that is published is in doubt.**

## 1. Two files that prove each other's axiom

An *axiom* is a sentence that Lean takes without a proof. File T has the axiom a and proves b from it; file U has the axiom b and proves a from it. Lean lays the files together and keeps, for each name, the proof. No axiom is left to see, and 1 = 2 is proved.

[pair.py](checks/pair.py) plants this in copies and runs check 3 (`checks/build.py`) of each folder, whole. The end of each is a theorem 1 = 2:

| How the axiom comes in | E3 and E4 as they are | Mended |
|---|---|---|
| nothing planted | pass | pass |
| written in the open | stopped, by the search for the word | stopped |
| the same, the word hidden by a string `"/-"` | stopped: "rests on [trick]" | stopped |
| added by a command, `addDecl` | stopped, the same | stopped |
| **by a command, in files that begin with `module`, under names that count as private** | **pass, both folders, the second reading by the kernel too** | stopped: "the file LoomE3.T has the axiom …" |

**Why.** The author of drawer-and-guard believed that `collectAxioms` is blind to all of these. In Lean 4.34.0 it isn't: with each file Lean keeps a list of the axioms under its theorems, made before the files are laid together. But that list leaves out names that count as private in a file with the word `module`. For those Lean looks at the files laid together, and there the axiom is gone. `leanchecker` reads each file on top of what it imports and finds each right.

**The cure**, five lines in `checks/Audit.lean` of E3 (series 01) and of E4 (series 07): go through the files one by one and refuse any axiom. Why that is enough (INFERENCE): if no file has an axiom of its own and the kernel accepts each file on top of those before it, then every theorem rests on theorems of earlier files, and at the bottom on Lean. One planted fault more in each `faults.py`; without the cure it passes.

## 2. Files that the kernel never read again

*Past the kernel* means: a command adds a theorem and tells Lean's kernel not to look. `leanchecker` is there to notice that. But `build.py` gave it the files *inside* `LoomE3/` and `LoomE4/` only, not `LoomE3.lean`, `LoomE4.lean` and `Borrow.lean` themselves. A false theorem put into `LoomE3.lean` passed checks 3 and 5. A file under another name, brought in by three lines in `lakefile.toml`, passed too.

**The cure:** these files go to `leanchecker` as well, and the audits and the fingerprints refuse a file of a folder that no check reads. One planted fault in each `faults.py`. **What stays:** a `lakefile.toml` can still take a file from somewhere else under one of the right names; the README of `E3-shelf` now says that every change of one must be read.

## What didn't change

No statement, no definition and no number of a theorem changed: 142 and 56 fingerprints in E3 and `E3-shelf`, 34 in `E4-shelf`, all as before.

## Is a published theorem in doubt? No.

[axioms.lean](checks/axioms.lean) lists the axioms of every compiled file, file by file:

| | Files | Theorems | Axioms of their own |
|---|---:|---:|---:|
| what is on main today: `reference/lean/E3` at `8ba9ad83` | 35 | 2,891 | **0** |
| all four folders after the series, 01 to 05 included | 258 | 14,271 | **0** |

The kernel has also read all files of the four folders again, `LoomE3.lean`, `LoomE4.lean` and `Borrow.lean` with them, and `LoomE3.lean` of main. Left out are `Main`, `E4run` and `Whole`, three programs without a theorem.

For the owner, outside this repository: the makers of Lean might like to know. PROPOSED; nothing was sent.
