# May the run sheet go into the repository?

**I changed the tool itself: nine lines are new, twenty are gone. Somebody else must read them first:** [CHANGED-LINES.diff](CHANGED-LINES.diff).

| Question | Verdict |
|---|---|
| The third form as delivered (128 lines, c8a3dbc1) | **RETURN**, for small things. No false alarm and no false `finished` in 9,854 genuine runs, but one false `finished` and one second run left out in silence among my mishaps |
| The final form here (116 lines), [patches](patches) | **Ready after two steps:** a person or another agent reads the nine lines, and the ten checks of [WINDOWS.md](WINDOWS.md) pass on the PC |
| Do the patches fit? | **Yes**, on main and after the three installs or edition 4. If the sheet goes in first, the others still apply, to the same tree |

**Still open**

1. **The nine lines.** A subagent that hadn't written them read eight and found them right; the ninth (Go's `fatal error: `) came from its report and has no reader. It is a model of this same session, so this isn't the independent review.
2. **Windows and PowerShell 5.1: NOT RUN.** Wine only.
3. **Not about the run sheet, but urgent for edition 4: its form `without-L` breaks an older suite.** See the next section.

Written 2026-12-24T07:23:32Z. Statements are SOURCE, run here on Linux, unless marked.

## Found beside the way: edition 4 without `L`

With `without-L`, from its first patch on, suite `b8` gives other records than the repository keeps: 38 of its 102 runs lack the member `L` in `b8_price`. The other twelve suites are the same. `with-L` passes all 13 ([results/edition-4-suite-b8.txt](results/edition-4-suite-b8.txt)).

- The code that writes the member serves `b8` too (INFERENCE from the records and the source). The advice in OWNER.md there, that leaving it out "costs nothing now", isn't right as the patches stand.
- After it, `linux-quickstart.py ... suites` stops, and `check_pages.py` has 4 misses, with or without the run sheet.
- PROPOSED: don't install `without-L` as it is. Either take `with-L`, or let the evaluator leave `L` out for `a4-pair` only.

## 1. Page and tool

[READING.md](READING.md). What I changed in the tool:

| Change | Why |
|---|---|
| Lines and sheet are read as UTF-8 only | a record with a byte order mark was `finished` |
| `check FOLDER ""` is `No:` | it ended with 0 and left out the second run |
| Saving: 5 lines in place of 16, the same on both systems | the rename on Windows can fail when a scanner holds a new file (INFERENCE, not seen), and others couldn't read the folder. What it guarded besides, a folder exchanged during the save, the page excludes |
| Go's `fatal error: ` counts as a crash | a stack overflow in Go was `refused` |

The page said too little about what a check alone can miss: a line that pays nothing can be gone from anywhere, and any number of the last paid steps. Now it says so.

## 2. Genuine runs

Each one: make a sheet, compare every byte with a run through a pipe, check, check with a second run.

| Runs | Delivered form | Final form |
|---|---|---|
| Suites, sets, mixed starts and all other starts of editions 1 to 3 | 6,238, no complaint | 6,238, no complaint |
| Edition 4's set (`without-L`), its records those that the set keeps | 1,130, no complaint | 1,130, no complaint |
| Mixed starts, suites and edition 3's set on edition 4's evaluator | 94 + 2,392, no complaint | NOT RUN |

280 of the 936 suite runs are called in another way (graphs, admissions, certificates) and can't have a sheet; the page says so now.

## 3. Forty mishaps

[MISHAPS.md](MISHAPS.md), answers committed before the first run. Delivered form 38 of 40, final form 40 of 40. Two cases first failed through my own script. NOT RUN: a real loss of power, macOS, the full 60 seconds (the tests shorten them).

## 4. Windows

[WINDOWS.md](WINDOWS.md): point by point, the install, ten checks. In Wine 9.0 the tests pass with Python 3.12 and 3.14, 234 of 234.

## 5. Tests

- **The delivered tests saw 7 of 24 planted faults** ([list](results/plant-delivered.txt)). None of the last four repairs had a test, and nobody noticed a wrong key or a wrong number of bytes.
- **The new ones see 28 of 28** ([list](results/plant-final.txt)). `test_fixes.py` is gone, its cases are in `test_run_sheet.py`: 250 of 250 with Python 3.11, 3.12 and 3.13, warnings as errors.
- The old file also failed when it was started with `&` in a script, since the shell then switches Ctrl-C off. Mended.

## 6. The visitor

A fresh subagent saw only the page. Three sheets made, words and exits foretold rightly. Three foreign ones judged rightly: another build with the same lines (believed), a record and sheet changed together (not believed), a program that ran out of memory (no result). It named nine rough places; I mended six in the page, among them a false sentence of mine. Left: what to do after a `No:` in a second run, a word on the folder to start from, and which observer a sheet used. **Nobody has read the last wording blind.**

## 7. Patches

On `c6ef29ca`: [1-run-sheet.patch](patches/1-run-sheet.patch) (tool and tests), [2-pages.patch](patches/2-pages.patch) (pages and their check). One commit for both.

| Base | Fits | `check_pages.py` |
|---|---|---|
| main | yes | 89 as printed, 0 not |
| after the three installs (without their 04) | yes | 100, 0 not |
| after edition 4, `without-L` | yes | 99, 4 not: the four of `b8` above |

The delivered page patch changed the same line of `check_pages.py` as the three installs, so only one of the two could go in. Now it has a place of its own ([results/fit.txt](results/fit.txt)). NOT RUN: the fit after `with-L`.

**Nits left:** a mistyped parent folder is noticed only after the run; if only the printing fails, the exit isn't 0 though the sheet is whole; for a start above 8,000,000 bytes the reason stands only in `stderr.txt`; a number of a million digits takes Python 3.11 about 21 s to read.

Lessons: run the older suites after each form of a series, not only the form that was built first, and plant faults in the repairs of the last round too: here the newest four had no test at all.
New ideas: (1) `linux-quickstart.py ... suites` as a line in every install page (tools); (2) `plant.py` beside each small tool, so that a repair without a test shows at once (tools); (3) an end line that carries the paid total would let a check alone see lost last steps (next edition, PROPOSED).
