# The kept tests, and planted faults

SOURCE: Ubuntu 24.04, four processors, 16 GB; Lean 4.34.0 (SHA-256 of the download `caaa98356098c85dc0fcbbd28e1ec66f39eb6551829972b752ff20e1286b646b`, compared with nothing), OCaml 4.14, gcc 13, clang 18. Tree `427fef25`; "mended" is `919304a5`, with patches 33 to 40.

## What ran

| Test | Result |
|---|---|
| four proof folders, in a new clone, built once | build 529 s with other work beside it; E3 36 files, 3115 proofs; E4 65, 7038; E3-shelf 129, 6658; E4-shelf 276, 12,369. 0 fingerprints moved |
| the same four, mended | all pass, the same counts; 168 fingerprints in E4-shelf, one more, from patch 33 |
| `texts.py`, `false.py`, mended | 90 of 90; 29 of 29 |
| PROVE.md, PROVED.md (`check_page.py`), mended | as they say |
| all commands of the pages | 738 as printed, 0 not; mended 740, 0 not |
| shelf | 64 of 64 `MATCH`; with no yes 30 of 30 |
| edition 4's set on the evaluator, plain and renamed | 1790 of 1790 runs, twice; its own test 62 |
| edition 3's set, plain and renamed; the 13 suites | PASS |
| browser | 1790 runs agree; `edition4`, `alive`, `edge-cases` pass |
| compiled side: `a1_once` and the 23 kept tests | 24 of 24, with gcc of Linux through the stand-in of edition-four-final, not the pinned compiler |
| `a4_real`, `linux_compile_test`, second writer and its 20 slips | 12 of 12; all passed; 0 wrong, 20 of 20 |
| run sheet, signs, fractions, how much is alive | 259; 9930; 1411; 7: 0 not |
| 18 small ones that need no image (`plan_runs`, shapes, `p2_*`, …) | pass, as on main |
| the seven price rows of SHEET.md | my own check, [checks/sheet.py](checks/sheet.py): 840 questions, 0 not. With a 9 in place of an 8: 120 noticed |
| three planted faults that the joiner touched | 3 of 3 noticed |

**Can't run on Linux:** `check_pins.py` (it says INCOMPLETE), `test_a1_import.py` (needs `_winapi`). **NOT RUN here:** the whole lists of planted faults of the four folders (the author's run: 288 of 288), the page in a real browser, all of Windows.

One trap: Lean's download has a `clang` of its own. With Lean's `bin` first on the path `linux_compile_test.py` breaks off. That explains "clang 22 refused a file" on the list's page (INFERENCE): it isn't a compiler that a visitor would have.

## Ten faults of mine

| # | Fault | Noticed by | |
|---|---|---|---|
| 1 | the judge lets a text use a name of Lean's library | `texts.py` (86 of 90), `false.py` (26 of 29) | yes |
| 2 | the browser counts a step too early as "costs more than any allowance" | `edition4.mjs`; `compare.mjs`, 12 runs differ | yes |
| 3 | the browser counts a tuple one smaller | `alive.mjs`, 5 wrong; not `edition4.mjs` | yes |
| 4 | compiled programs: a line that has no ready one takes over parts of an old one | `a1_once.py`, only because one of its own planted faults no longer fits; not `a4_real.py`, not `a1_order.py` | yes |
| 5 | program 24 takes 0 < 0 as right, on the shelf and in the proofs' copy, all digests made anew | **only the audit of the proofs**. `run.py` says `MATCH` for all four inputs of 24, and `shown` for "0 > 0" | yes |
| 6 | `run.py` hands on `x > 0` as `x ≥ 0`, so that the right program says `shown` for x = 0 | nobody: shelf and pages pass | **no** |
| 7 | the reader of solver files cuts clauses to three literals: a proof about another formula is `shown` | nobody | **no** |
| 8 | page 13: 2q in place of 20q in the allowance that is "always enough" | nobody | **no** |
| 9 | an axiom that proves everything, in the file of the carried theorems | nobody | **no** |
| 10 | a main theorem taken off the lists | nobody; one less in the count | **no** |

- **6 to 8 have one cause:** the program is proved and the way to it isn't. Patch 40 brings `examples/run_test.py`, which notices all three and passes on the unhurt tree. It needs no evaluator and takes a second. The same patch closes 9. For 10 see [03-JUDGE.md](03-JUDGE.md).
- An eleventh, a letter below 32 written wrongly in a compiled record, was noticed by nobody and can't matter: the compiler takes no document with a backslash, and raw letters of that kind aren't JSON.
