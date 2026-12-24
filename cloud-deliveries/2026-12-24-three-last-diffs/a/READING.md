# A. The proofs: MY-LINES.diff read line by line

**GO.** All SOURCE, run here with Lean 4.34.0 on Linux, unless marked. NOT RUN: Windows; the blocks of the package's INSTALL.md in PowerShell (I applied the same patches with Git and got its names).

**1. No theorem was weakened.** [Dump.lean](Dump.lean) takes the type of each named theorem and every definition and inductive type of `Shelf` and `LoomE3` that the type reaches, and hashes type and value ([before](statements-before.txt), [after](statements-after.txt)).

- 24 theorems are in both trees, 09's four among them. Type and all definitions under them are the same.
- The two on program 10 have new names. `acceptsLeast` is the old statement with the answer named `least`, which is the old value. `smallest` is stronger: it speaks of any run, the old one only of a program that returns at an exact price. The old form follows, and `Audit.lean` derives it.
- `least` is the only definition that was added. The folder `Shelf/Walk` and the text `../E3/LoomE3` are byte for byte those of the forerunner and of three-installs.
- What `LoopBridge.lean` lost (`loopRoot`, `mainRoot`, `positiveReturn`, `joinedReturns`, `joinedSmallest`) stood under no theorem that is left.
- The README's changed sentences are true. "With a wrong row the program doesn't give this answer" follows from `least_iff`.

**2. Can a definition be emptied while every pin stays? Yes.** I tried eight weakenings ([weaken.py](weaken.py)), each with a proof that builds. **Seven of eight were noticed by nobody** ([log](eight-as-delivered.txt)): three definitions of 09 and 10, one of 06, and three statements that are named in the check but not written out. For example, the input of 09 can become 0 for more than two points, and `shelfShortestRun` then says nothing there. `Audit.lean` says honestly that it unfolds only 08's definitions, and the README tells a reader to read them. **So this is a gap in the guard against later changes, no fault in what goes in now**: by point 1 the definitions are the right ones today.

[more-pins.patch](more-pins.patch) closes it: 42 lines in `Audit.lean`, no theorem touched. With it all eight are noticed ([log](eight-with-more-pins.txt)). It is mine, so it needs a reader, and the package needn't wait for it. Not pinned even then: `value_plain`, `value_ruled`, `value_of_run`, `returns_of_value` and `lucas` (names only), and the definitions of `../E3`, such as `Returns`.

**3. From nothing, one thread:** passed, 965 theorems on Lean's three axioms, 40 files read again by the kernel, all four programs those of the shelf ([log](build.txt)). `quotes.py` and `pins.py` of `../E3` pass. The folder's own 21 faults: 21 noticed. I ran those with more-pins in place, not on the package as delivered.

**4. The install.** Both orders apply without a failure and end in the same tree, `cdc0ede34caa024a7bc2d75b1c9958de08b1315d` after 14: 01 to 08 and then 09 to 14; and the evaluator (06) first, then the shelf (01, 02, 03, 05) as separate commits, then 07, 08 and 09 to 14. `reference/lean` is `b895186a...`, as the page says, also on 07 and 08 alone. 15 to 19 go in singly, and in the two orders that I tried. The eight patches of edition 4's final series also apply on top of this package, though they were cut on the old one.

**5. Nothing of the 981 KB is left.** The 16 files occur in no commit and in no patch; the eleven patches and the second form of 19 are 256 KB together. No page, list, import or check names one of them. `Ladder` in `Period.lean` is a definition, not the file.
