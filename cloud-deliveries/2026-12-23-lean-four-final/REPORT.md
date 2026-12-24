# Edition 4 in Lean, final

Written 2026-12-24T01:24:59Z, after everything else here was pushed. Against 4f07c55f64c65d85cfdf6802b48e21183f93eb77.

| What | Verdict |
|---|---|
| fit.patch | **PASS WITH NITS** |
| nits.patch | **PASS** |
| Sharper.lean | **PASS** |
| range.patch | **PASS** |
| **The folder E4 with the five decisions**, [patch/E4.patch](patch/E4.patch) | **Complete, PROPOSED.** All nine checks pass from nothing, and all four of edition 3 before and after. **It needs a reader who isn't me** |

The first four are in [1-REVIEW.md](1-REVIEW.md). To install: [INSTALL.md](INSTALL.md), **after** the nine patches of edition 4.

## Still open

1. **A reader for what is new and mine:** `Steps.lean`, `checks/edition3.py`, `checks/Beside.lean`, `checks/testset.py`, README, THEOREMS. `DivisionRange.lean` is Sharper.lean with one theorem reworded.
2. **Windows itself** is NOT RUN. Lean for Windows under Wine is: see below.
3. **The page isn't frozen.** The text is bound to its bytes at `1e2c98c`. If they change, check 2 says so; then follow [2-DECISIONS.md](2-DECISIONS.md), last section.

## What was done

- **The five decisions** ([2-DECISIONS.md](2-DECISIONS.md)). Prices, comments, theorems and examples follow the page of claude/cloud-2026-12-23-edition-four at `1e2c98c`. All 43 quotations are found in the pages.
- **R steps are enough for the short division:** proved, for all numbers (`short_steps_enough`). Also that R+1 are enough for `and`, `or`, `xor`. That one entry of the list is one step is the page's unit and can't be proved. For the long division Lean claims nothing about steps.
- **Stored answers** made anew with the evaluator of edition 4: 21 were different, just those foretold. Now 0 of 305 differ.
- **New: edition 4's own test set.** The Lean text gives the frozen records' answers in all 552 documents. Nobody had compared the two.
- **Edition 3 may grow** ([3-GROWTH.md](3-GROWTH.md)). With PELL.patch on top all checks pass, and name the new file and its 30 theorems.
- **Skipping is said.** Check 7 no longer goes by names, and each check says what it leaves out.
- **README and THEOREMS** ([4-READERS.md](4-READERS.md)). Two readers who knew nothing: 40 sentences read twice, then 23. They found real mistakes in my words, now corrected. No third reader has read the last version.
- **Windows paths.** Seven kinds of path are asked at each build. Lean for Windows, under Wine, builds the whole folder, and its `e4run.exe` gives the same 305 answers byte for byte. With the reading of `\` taken out, the first command of INSTALL.md fails there.

## Twelve planted faults

All noticed ([logs/twelve.txt](logs/twelve.txt)). Each was put to all nine checks; where the text no longer builds, some couldn't run.

| Fault | Noticed by |
|---|---|
| Decision 1: R steps | 3, the build |
| Decision 2: remainder before quotient | 3, the build |
| Decision 3: "refused" for "incomplete" | **1 alone**, the quotation |
| Decision 4: lower end one too low | 3, 5, 9 |
| Decision 5: 2R steps | 3, 5, 9 |
| The list of steps one place too long | 3 |
| A Windows path cut one sign too far | 3 |
| A theorem says less, its proof still fits | **7 alone** |
| One stored price one less | **5 alone** |
| A line feed more in the descriptor | **2 alone** |
| Edition 3 gets a program and an old document changes | **6 alone** |
| A borrowed theorem arrives under another name | 3; for one that nothing uses, 8 (in `faults.py`) |

The folder's own list, now 46 faults, was run whole: all noticed, the control passes ([logs/faults.txt](logs/faults.txt)).

## The patch

| File | SHA-256 |
|---|---|
| patch/E4.patch | `e5f237798f3c9eb03b0ff8e970642e3cd6c7ea084988e3f1f8b2563f10462dc0` |
| patch/COMMIT.txt | `feda7c87f9085c234e8288023772b22704a143e61437b80a0fe806c9dbba6cae` |
| patch/SHA256SUMS.txt | `28de9ff3fb953207ca344653ccc8b287fe62e556ff22a3e5c0b438d625f86db1` |

73 new files, none changed. Checked on two trees: 4f07c55 with the nine patches ([logs/after-edition-four.txt](logs/after-edition-four.txt)), and 4f07c55 alone, where checks 1, 2 and 9 were given the page of the other tree ([logs/after-4f07c55.txt](logs/after-4f07c55.txt)). Without that they fail there, on purpose. Edition 3 before: [logs/before.txt](logs/before.txt).

## NOT RUN

- Windows and macOS. Under Wine only `lake build` and `e4run` were run, not the Python checks.
- Edition 3's own planted faults. Its folder isn't changed.
- PELL.patch with the two corrected sentences; I haven't seen them.
- The Pell test and the Wine build came before the last changes to README, THEOREMS, OPERATIONS, `later.py` (a comment) and `faults.py`. No Lean file has changed since.

Two subagents read README and THEOREMS. All else is my own work.

Lessons: a check that has never failed is only a hope: check 8 passed everywhere, and I had to plant a fault for it before it counted; and Wine with a stub of one library gives real Windows paths in minutes, where three deliveries had only argued about them.
New ideas: PROPOSED (1) the same list of steps for the long division, whose proof the page has in words (editions); (2) check 9's comparison for edition 3's sealed test set too (editions); (3) let README and THEOREMS of edition 3 be read by somebody who knows nothing, as here (pages); (4) Lean for Windows under Wine as a regular check in cloud runs (tools).
