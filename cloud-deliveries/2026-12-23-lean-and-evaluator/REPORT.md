# The Lean folder and the faster evaluator, read

Written 2026-12-24T02:53:36Z, after everything else here was pushed. On 4f07c55f64c65d85cfdf6802b48e21183f93eb77.

| What | Verdict |
|---|---|
| **(a) The Lean text of edition 4** | **PASS WITH NITS**, mended here. The theorems say what the words say, but for one phrase. None is true for a trivial reason |
| Its check 8 | **RETURN**, mended: it compared a number, so a lost theorem could be made up for by a new one |
| **(b) The four steps of the evaluator** | **PASS.** 3,000 drawn starts without edition 4 and 3,000 with it: no byte of a record and no exit differs |
| **(b) `step.py`** | **RETURN.** It can undo somebody else's commit, and a locked file leaves it stuck. A page of plain commands takes its place |
| (b) The kept test | **PASS WITH NITS**, mended: it sees five more faults, all of which every stored test let pass |
| (b) The open rows of the source gate | **Accept them.** Ten at random judged, none bad |
| **Order** | **(b) first, now.** Both orders end in the same tree |

**To install**

| Package | Page | Patches |
|---|---|---|
| (b), at once, on `main` | [b/INSTALL.md](b/INSTALL.md) with `$K = 'main'` | `b/patches/main/` 1 to 6, one commit |
| edition 4 after that | its own page, with two patches moved | [order/](order), see [ORDER.md](ORDER.md) |
| (a), after edition 4 | [a/INSTALL.md](a/INSTALL.md) | `a/E4.patch` |

## Still open

1. **Windows: NOT RUN.** That is `run.py build`, `run.py run`, `check_pins.py`, the images, the source gate there, and both pages in PowerShell 5.1 itself. I ran them in PowerShell 7 on Linux.
2. **What is new and mine has no other reader:** patches `5-tree` and `6-kept`, `pin.py`, both pages, `nits.patch` of (a). Together about 100 changed lines, without tables and lists.
3. **For the owner:** the rows of the source gate, 2,971 on `main`. My advice is to accept them ([ROWS.md](ROWS.md)).
4. **The price of the long division.** If it changes, [PRICE.md](PRICE.md) says what to do, in ten steps. (a) waits for it, (b) doesn't.
5. The page of edition 4 needs new digests for its two moved patches, and `b/pin.py` in place of `new_images.py`.
6. `run_capped.py` isn't on the page of (b): whoever holds the slots should say how. Open since the reading before this one.

Statements are SOURCE, run or read here, unless marked.

## 1 and 2. The Lean folder

[LEAN.md](LEAN.md). Built from nothing, all nine checks pass, before and after my changes. No axiom beyond Lean's three.

- **The wrong phrase:** R is not "the greatest width that the result can have". For `xor` of two numbers of the same width, for a product by one digit, and for 3 digits by 2 it is one more.
- **Eight planted faults:** five were noticed by the nine checks, three of them by one check alone. One was noticed by nobody and is now. Two sat in the checks themselves: the nine checks see neither, and `faults.py` saw only one, now both.

## 3. The price of the long division

[PRICE.md](PRICE.md). **One definition, two lines of worked examples, no theorem.** I made the price greater by 1 and built: just these two lines fail. Then checks 5 and 9 name 44 and 52 differences.

## 4. `step.py`

[STEP.md](STEP.md), thirteen trials. The two musts:

- HEAD moves *while* `try` runs, in a file that the step changes too: it says `PASSED`, `commit` commits, and the other change is gone.
- `run.py` is locked: the patch is half applied, and `undo` refuses for ever, because "somebody else changed core.ml".

**A few plain commands are safer,** if they run in a clone. The repository then sees a single `git merge --ff-only`. Nine trials with somebody's work in the way: nothing of theirs was lost.

## 5. The kept test

[KEPT.md](KEPT.md). Of the five faults it missed, four can happen by accident. The suites see one of them, the test now sees the other three. My drawn starts found a sixth that every stored test let pass: a site that doesn't exist is read as another one. Now seen.

## 6. Old against new, time and memory

| | Starts | Runs of old and new | Payments | Differ |
|---|---:|---:|---:|---:|
| `main`, after step 4 | 3,000 | 14,892 | 175,808 | 0 |
| `main`, after step 5 | 3,000 | 14,892 | 175,808 | 0 |
| edition 4, after step 4 | 3,000 | 15,412 | 175,172 | 0 |
| edition 4, after step 5 | 3,000 | 15,412 | 175,172 | 0 |
| edition 4, programs of edition 3, after step 4 | 500 | 2,524 | 30,868 | 0 |

Each start with ample budget under both observers, then with three budgets that end inside the run, then with a stop from outside or a slip in the document. The generator is my own. It sees planted faults: 231 differences in 60 starts for choices without regard to capitals. Standard error is the same too.

| Processor time, most memory | Before | After step 1 | After step 4 | After step 5 |
|---|---:|---:|---:|---:|
| **loop of 30,000 rounds**, 977 MB of record, on `main` | 46.4 s, **90 MB** | 37.9 s, 17 MB | 32.5 s, 17 MB | 31.9 s, **17 MB** |
| the same, on edition 4 | 43.7 s, 90 MB | | 32.7 s, 17 MB | 33.5 s, 17 MB |
| 16,001 sites | 4.60 s | | 0.84 s | 0.71 s |
| 1,001 sites | 0.06 s | | 0.05 s | 0.05 s |
| **one bucket**, 9,625 sites | 2.87 s | | 4.59 s | **2.55 s** |

All sets pass on the final images: edition 3 in four forms, edition 4 in three, 13 suites on both images, the kept test ([logs/sets.txt](logs/sets.txt)).

**One bucket:** mended, three lines. The first form of my mend opened three guards in the source gate; the final one opens none.

## 7. The rows

[ROWS.md](ROWS.md). Four in five say one thing: the lines of the probe go through three functions that have a new text.

## 8. The order

[ORDER.md](ORDER.md). (b) can go in now. Two patches of edition 4 had to be made anew, and are. Patches 2 to 8 fit unchanged.

## Not run, and small things

- NOT RUN: compiled programs (the six patches don't touch them); macOS; Lean on Windows; `faults.py` of (a) whole. I ran the parts that concern my changes.
- With the machine under heavy load the set of edition 4 once said `2 incomplete` on the probe image: a run took too long. Alone it passes. The page says so.
- One commit in place of four. The steps apart were tested by the two readings before this one, and steps 1 to 4 here by the gate.
- No subagents were used: the parts leaned on the same trees and images.

Lessons: rehearse a page by running the very lines of the page, and look at every number they print: that found a wrong claim of mine about quotation marks, a loop that ran 13 suites too few because PowerShell takes `$S` and `$s` for one variable, and a filter that printed nothing.
New ideas: PROPOSED (1) every change goes in from a clone, by `git merge --ff-only`; the pages of edition 4 could do the same (installers); (2) `faults.py` gets one fault for each way in which each check can go blind, and is run after every change of a check (Lean folder); (3) a tool that runs the PowerShell blocks of a page with stand-ins, as `tools/reh.py` does, for every INSTALL.md (tools); (4) hold back patches that carry tables of places, and let one tool write the tables at the install, so that two changes don't collide (evaluator).
