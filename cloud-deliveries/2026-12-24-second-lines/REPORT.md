# The second reader's report: the playground with edition 4, and the first five proofs

## Verdicts

| | Patch | Verdict |
|---|---|---|
| A | 1 engine | **GO with my mends** (06). Two faults at the edges of its limits |
| A | 2 page | **GO with my mends** (06): a run that the page cuts off could be read as an ending |
| A | 3 tests | **GO** |
| A | 4 pages | **GO as fitted** (07, 08). It didn't fit the series any more, and one false sentence had been missed |
| A | 5 begin with 4 | **GO as fitted** (09), if the owner says yes |
| B | the proofs of 01 to 05, both editions | **GO** |
| B | the step from edition 3 to edition 4 | **GO. True as it says,** for every program, input, allowance and schedule. It is silent on whether edition 4 lets the start in; that is now proved too (11) |
| B | the lines in both audits and both `check.py` | **GO** |
| B | PROVED.md | **GO with my mends** (10). One phrase would have been false from the day of the freeze |

Nothing got a no. No theorem and no definition is wrong. The function `check` of `e4/1` is not judged: series 07 of after-the-freeze replaces it.

## Order of installation

1. After the freeze: the series 01 to 12 of after-the-freeze and the owner's patches, as its INSTALL.md says. **B is in there already** (series 12 and `i`).
2. `apply_more.py CLONE`: my folder [patches](patches), 01 to 11. Details and trees: [INSTALL.md](INSTALL.md).

**Tree at the end,** with every patch of the owner's and 09: `cf358a41a0621c3e652eacaf681e7123760dd5fe`, on after-the-freeze at `70ab9a5`. All 288 choices that the owner can make were tried: in each, what belongs there fits.

## Still open

1. **The owner:** begin with edition 4 (09)? My lean is yes, as playground-four's. The questions on the limits stay the owner's too; I would keep a million steps and 1 GB.
2. **Nobody but me has read 06, 10 and 11,** the fitted words of 07 to 09, and `apply_more.py`. After the two visitors I changed the sentence on the working space, one on dividing by 0, and two in PROVED.md.
3. Edition 3 on the page still has no limit: a run without end fills the memory. Left as it was, on purpose.
4. "Nothing: its value is the result" also stands at a refused step. Older than edition 4, not touched.
5. If the frozen bytes of edition 4 differ from the series, the comparisons have to run again.

## What was run

SOURCE, all here, on Linux. Details: [01-PAGE.md](01-PAGE.md) for A, [02-PROOFS.md](02-PROOFS.md) for B.

| | |
|---|---|
| the page's engine against the reference | 1,500 drawn starts near a limit, an allowance or a wrong kind: 0 differ. The repository's comparison, 1,571 starts: 0 differ |
| the page's true limits, just below and above | as worked out by hand; three cases fail without 06 |
| browser | Chromium: both editions, every kind of ending, 360 pixels wide |
| Lean from nothing | both folders pass; no axiom of their own in 259 files |
| planted faults | mine: 6 of 6 in the proofs, 7 of 7 in the engine. The folders' own: 85 of 85 and 70 of 70 |
| Lean against the evaluator | 120 inputs, 560 runs, both editions: 0 differ |
| edition 3's starts under both profiles | 650 of 658 the same; the other 8 are due |
| the checks of after-the-freeze on the whole tree | A to J, as it says: 46 `MATCH`; layout `0 wrong`, 20 of 20; `PASS` 12 of 12; `All passed.`; 162 as printed, 0 not; `as they say` |
| fresh subagents | one for the page, two for PROVED.md |

After-the-freeze got its last commit while I worked: one digest more in `reference/lean/E4/checks/edition3.txt`. My runs in the table are on the tree before it (`c4590e5e`), which differs in that one file. On the new tree I put all patches on again and ran the check that reads the file (`E4/checks/edition3.py`): it passes. A (E3-shelf from nothing) ran before my patches, which don't touch that folder. E to I ran before I mended a pair of quotation marks in the page's `examples.js`, which none of them reads (INFERENCE).

**My own slips:** that pair of quotation marks stopped the whole page, and only the last run on the whole tree showed it. My first draw missed one planted fault. Two of my document tests in the browser were wrong, not the page.

**NOT RUN:** Windows, macOS, Firefox, Safari, a real telephone; memory in the browser near the limits (measured in Node only); real visitors; `compiler/check_pins.py`.

Lessons: a limit has to be tried with every quantity that a run keeps, not with the values alone; the allowances that stand beside each step filled the memory unseen (`checks/edge.cjs`).
New ideas: PROPOSED (1) for each theorem that carries something over, plant a mapping that forgets a field: what no step looks at, no theorem on steps fixes (reference/lean, both checks) · (2) give `enters` of 01 to 05 for edition 4 by `enters_on4`, one line each, and carry 06, 07, 09, 11, 12 and 14 over the same way (reference/lean/E4-shelf) · (3) judge an evaluator that has limits by the record of one that has none: work out from the record where it must give up (`checks/near.cjs`; also for the compiler's limits)
