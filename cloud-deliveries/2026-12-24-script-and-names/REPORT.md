# The compile script, and names in a proof

## Verdicts

| | Delivery | Verdict |
|---|---|---|
| A | The compile script, `many-compilers` patch 1 | **GO, in the form here.** No false `SAME`, in 31 trials of my ten cases, 1,500 drawn pairs of records, and 843 starts with each of two compilers. The new header is right. Four small mends |
| | Its page, patch 2 | **Not as it stood**: it called refusals equal "byte for byte", and they aren't compared. Rewritten; needs the owner's yes |
| B | 0635, names and new definitions | **Right, and not usable as it is.** The theorems hold; nobody has a program in the form that they ask for. Replaced |
| | 0640, choices renamed | **Right.** The theorem is taken into the same text. Not taken: its lemmas on branches, which no theorem on runs uses |
| | In their place | **One text of 480 lines for both theorems and both editions**, instead of 1,642. It covers more: definitions in any order, new ones anywhere. **GO after a reader**: it is mine |

Details: [SCRIPT-READ.md](SCRIPT-READ.md) for A, [THEOREMS-READ.md](THEOREMS-READ.md) for B, [INSTALL.md](INSTALL.md) for the four patches, their order and tests.

## Open

1. **The owner**, two questions:
   - Patch 3: may the page on compiling say that six versions of gcc and clang were tried on 843 programs of the test set without a different answer, and that this speaks of these programs alone?
   - Patch 4: may the page on proving a program show that a proof still holds after a change of names or a new definition, with an example of a few lines?
2. **Somebody else must read my lines**: `Renamed.lean` (above all `Alike` and the statements under "For use"), the mends in the script, both pages. Lean has checked the proofs; that the statements say what the pages say, only I have read.
3. Patch 3 goes on the owner's g, patch 4 on the owner's i. If one of these gets a no, so does mine.
4. **Not proved, and said on the page:** that a renamed *file* is read as the renamed program. `prepare.py` compares the file with the Lean text each time. And a new definition can make the evaluator refuse the file.
5. The page's way to a proof is for edition 3 only, as before. The theorem holds in edition 4 too, tried with one program.
6. Edition 3's own test runner still uses the old header, so Ctrl-Z can end a run there. The author said so; nothing is changed.

**NOT RUN:** Windows, macOS, ARM. The whole 843 starts with gcc 9, 14, clang 14, 20 (every twelfth; the whole numbers are the author's). The whole fault sets of the four proof folders: of `E3-shelf` only those that name programs 01 and 11. `check_pins.py`. `E4-shelf` from nothing ran before my last change in `E3-shelf`, which moved two examples out of the library; it doesn't import them.

## What may be said in public

| After | Sentence |
|---|---|
| patch 3 | Compiled with six versions of gcc and clang, 650 of edition 4's 843 test programs gave the evaluator's record byte for byte; 124 don't compile, 66 are refused by both sides, 3 broke off at a limit of the build. No other answer was seen. |
| patch 2 | Proved in Lean, for editions 3 and 4: if two programs differ only in the names of definitions and sites, the order of definitions, or definitions added, then what one returns the other returns, at the same price. The same for renamed choices, if the input is renamed too. |

**Not to be said:** that a compiler or the compiled program is correct; that names never matter (in the record, in a schedule and at admission they do); that Lean proves anything about files or compiled programs.

## What was done

- **Before opening anything** I wrote down [ten ways to a wrong belief](before/TEN.md) and [what I would state](before/STATEMENT.md), and pushed both.
- **A.** Mended: a compiler at a relative path wasn't found the second time; one that makes no program gave a traceback; another kind of processor was called tried; `SAME` now says "for this one start and this one compiler". The script's test has each of the first three, and fails on the script as delivered.
- **B.** 600 drawn programs, renamed, reordered and extended at once: no answer, price or step changed. With a condition broken, the comparison noticed.
- **Used:** programs 01 and 11 carried over in 2 and 5 lines, the page's `square` with proof and price in 7. A subagent that knew only the page did a third at the first try, and saw why a fourth isn't covered.
- **From nothing**, by the folders' own checks: `E3` 36 files, `E4` 49, `E3-shelf` 69, `E4-shelf` 120, all passed. No old statement moved. A weakened `run_before` is noticed by the guard and by the audit.
- **Pages:** 455 as printed, 0 not; the pages on proofs as they say.
- **One fault of my own, found late:** my two examples stood in the shelf's library. There a fault planted in program 01 broke them too, and the test of the guard could no longer show what it is for. They now stand beside the audit.

The finished tree, with a to j and these four on the stand-in for the freeze: `d18302fe9183ffff968a29a4e9ee3919c86ca569`.

Lessons: an extension of a program is a renaming too, if calls to what isn't there are sent to what isn't there; look for one map before proving two theorems. And a file that uses a theorem must not stand where faults are planted in that theorem, or every fault is "noticed" for the wrong reason.
New ideas: PROPOSED (1) `run_before` lets one proof serve all copies of a definition, so the shelf's pages could offer proved parts to copy (`examples`, `E3-shelf`) · (2) `prepare.py` could propose `place` itself, by comparing bodies without names (docs/start/prove) · (3) `checks/drawn.py` draws whole programs with rules and choices for both editions; run it on compiled programs against the evaluator (development tests) · (4) a check of a sentence with numbers on a page: a reader is asked whether they add up (all pages)
