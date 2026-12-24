# Review of second-lines 06, 07 (and variant), 08, 09

SOURCE = read or run here (Linux, Node 22.24, Chromium 159), INFERENCE = concluded. Tree: treeA. Nothing in it was changed.

| Patch | Verdict |
|---|---|
| 06-page-mends | **GO with mends** (F2: one false sentence; F3: its borders are untested). The engine's lines are right |
| 07-browser-runs-both | **GO with a mend** (F4: one leftover on a page that it doesn't touch) |
| variants/07-without-g | **GO**: same added lines as 07, only context differs; applies on "a only" |
| 08-browser-runs-both-shelf | **GO on treeA; NO as it stands if programs 21/22 are in** (F1): doesn't apply there |
| 09-begin-with-4 | **GO with a small mend** (F5), if the owner says yes |

## Findings, worst first

**F1 (blocks the join) · 08 against examples/README.md:63 of treeB.** SOURCE. `git apply --check 08` on treeB: `patch does not apply`; 07 does. j/k changed "(15 to 20)" to "(15 to 22)". `apply_more.py` finds "the browser runs only edition 3", so it doesn't leave 08 out but STOPs there; 09, 10, 11 never go in (INFERENCE from its code). In treeB the sentence is false once 01-06 are in: 21 and 22 run on the page's engine. Use this 08 for the joined tree:

old: ` with **Open a file** to step through it, but not one for edition 4 (15 to 22): the browser runs only edition 3. That way`
new: ` with **Open a file** to step through it. That way`

(Or install 08 before j and k; then j and k don't fit and must be made anew.)

**F2 · playground/app.js:170, false sentence.** SOURCE. "The lengths of the two numbers alone fix all this" is false for `shl`: 0 and 1 are both one digit long. Smallest case: 0 shl 1 has 4 counters of 3 digits (to 6), 1 shl 1 has 4 of 4 (to 8). In the grid 8 length pairs show two texts, all `shl` with a 1-digit left number (table E4-b: `shl.zero` / `shl.natural`). Similarly `divmod` by 0 has no working space and by 1 has some.

old: `The lengths of the two numbers alone fix all this`
new: `Only the lengths of the two numbers, and whether one of them is 0, fix all this`

Every other part of the sentence (number of counters, their digits, "count to", the extra digits) is right on all 23,400 pairs. The text of example 18 is right: it speaks of division only and excepts 0.

**F3 · playground/test/edition4.mjs: the borders of the limits aren't tested**, though playground/README.md says it tests "the limits of the page". SOURCE. Faults I planted in a copy of loom.js:

| Fault | edition4.mjs | compare.mjs |
|---|---|---|
| A `xor`, equal lengths: greatest possible size a, not a-1 | **not seen** | **not seen** (doesn't compare `possible`) |
| B `shr`: `b<bits(a)` for `b<=bits(a)` | seen (2 wrong) | seen |
| C 1,000,000 digits: `>=` for `>` | **not seen** | **not seen** |
| D kept digits without the construction allowance | **not seen** | **not seen** |
| E kept digits without the values | **not seen** | **not seen** |
| F digit limit before the refusal for construction | seen (9 wrong) | not seen (no such start) |
| G step limit one too late | **not seen** | **not seen** |
| H remainder 0 counted as 2 digits | not seen | seen |

The code itself is right at each border (checked below). Mend, tried: seven more cases, in r3/edition4-tests.diff (for playground/test/edition4.mjs only). All pass on the true engine; A, C, D, E, G then each give `1 wrong`.

**F4 · docs/start/EDITION-4.md:13, leftover.** SOURCE. "To try it you need Linux and the evaluator". No longer so: all four files of docs/start/edition-4 run in the page's engine with the page's answers and prices (product-4 8 steps, product-3 1,889, power-4 644, power-3 41,487 in 0.6 s). Only in trees with owner's f, so a separate mend that needs f and 06:

old: `To try it you need Linux and the evaluator, the program that runs Loom:`
new: `The files of parts 1 and 2 also run [in the browser](RUN.md#in-the-browser-on-any-system), which shows the same results and prices but writes no record. To type the commands here you need Linux and the evaluator, the program that runs Loom:`

**F5 · 09, README.md:11.** SOURCE. "Most examples here were written for edition 3 and say so". With owner's a alone, pages 01 to 14 of the shelf and examples/README.md don't say so; only the playground's line "Edition 3 (profile …)" does. The rest of the sentence holds: 57 starts of edition 3 (17 of the page, the shelf, docs/start) end the same with the same allowances left under `a4-pair`, 0 differ.

old: `Most examples here were written for edition 3 and say so; they give and cost the same in edition 4.`
new: `Most examples here were written for edition 3; they give and cost the same in edition 4.`

**F6 (small) · 09 and docs/start/MODEL.md:59.** WRITE.md and README.md say "take edition 4", MODEL.md tells the model "otherwise `a3b-pair`". Not false. Left to the owner.

**F7 (known, small) · very long numbers freeze the page while they are drawn, not computed.** SOURCE, times of one press of "To the end":

| Document | with 06 | before 06 |
|---|---:|---:|
| shift, price of 300,000 decimal digits (0.6 MB) | 3.3 s | 4.9 s |
| the same, 1,000,000 (2 MB) | 21 s | 6.6 s |
| the same, 3,900,000 (7.8 MB; about the longest that fits) | 42 s, after 13 s of loading | not run |
| endless loop, W of 1,000,000 digits | 64 s, then "Not finished" | 91 s, still running |
| the same on edition 3 | 79 s, still running | same code |

The engine takes 0.12 s for the 7.8 MB one; the rest is decimal text. So removing the price limit makes one kind of absurd document slower, but it ends, and a worse freeze was there before with a shorter document, on edition 3 too. No reason against 06. (01-PAGE.md's "1.6 s for 300,000 digits" was 3.3 s here, on a shared machine.) If wanted later: shorten numbers over some 10,000 digits in drawAllowances, drawPrice, drawOutcome and drawLog.

**F8 (note, no mend) ·** At a limit on values the last step was begun, not paid, but counts in "Step 4 of the 4 made here". The box says "Not finished", so nobody is misled.

## 06 line by line

- **Order.** Before-quote stop, work, construction, hold, then the digit limit, then kept, then commit: as E4-e asks. E4-e fixes no order for limits other than result length, so taking the price limit away is allowed, and the refusals now are those of the edition. The certified stop comes before 2^b is formed. `BrowserLimit` has no user left.
- **Kept digits.** Each step keeps one new W and one new C (`before` and `after` share them), at most bits(W)+bits(C) of the grant. Long prices can't pile up: a paid non-zero shift by a long amount needs a+y digits and so meets the digit limit; the others' prices are short (INFERENCE). Loops with 100,000 and 10,000 digits stop at step 24,083 and 240,798.
- **1,000,000 steps.** Exactly that many: "Result: 7", "Step 1000000 of 1000000", "Paid in all". One more: "Not finished", "Step 1000000 of the 1000000 made here", "Paid so far". Back: "Step 999999 of the 1000000 made here".
- **1,000,000 digits.** 1 shl 999,999 gives a result, 1 shl 1,000,000 "Not finished".
- **Singular/plural.** Counters are always 4 or 8 with at least 3 digits, extra digits at least 2: no "1 counters".
- index.html's "and", the text of example 18, playground/README.md: right. Editing 17 to 23 gives 95/8, 5 to 0 gives 10/3 with no working-space row.

## 07, 08, 09: the sentences

True on treeA: README.md 11 and 54, MODEL.md 5, RUN.md 17, SHEET.md 50, WRITE.md 49, examples/15:11, examples/README.md 63. In "a only" (built by hand) variant 07 and 09 apply and are true but for F5. In "b without a" 08 goes in and is true, while README.md there says "It runs **edition 3**, the newest set of rules": false, but INSTALL.md names it. No other leftover found in README, docs, examples, playground, contrib, reference.

**The shelf in the page's engine (Node).** All 44 starts of 01-22 give the answer and prices of the shelf's README or answers.json (ans.cjs, 0 differ); the largest took 0.14 s and 67 MB. In Chromium I also opened both inputs of 16 to 22 with "Open a file" and pressed "To the end": same endings, at most 51 ms, no script error.

| | steps | s |
|---|---:|---:|
| 10 edition-4, d=2 / d=109 | 329 / 2,415 | 0.03 |
| 16, 50 digits / 100 digits | 4,916 / 9,740 | 0.07 |
| 17, 64 equations / solution | 3,508 / 10,907 | 0.07 |
| 18, 8 wires | 9,458 | 0.06 |
| 19, N = 4000 | 4,549 | 0.04 |
| 20, both inputs | 3,656 / 1,792 | 0.05 |
| 20, graph-42 | **1,000,000, Not finished** (10.9 of 23.1 million work), 1.1 GB | 4 |
| **21**, both inputs | 5,263 / 2,336, answers 1 and 5, 35008/2332 and 14904/973 | 0.10 |
| **22**, both inputs | 6,253 / 6,517, circuit.0 and circuit.1(13), 49774/5177 and 52551/5488 | 0.08 |
| 22, my circuits with 12 to 16 lines | up to 11,548 | 0.08 |

graph-42 is the only shelf file that the browser can't finish; page 20 doesn't claim that it can, and RUN.md explains "Not finished". The READMEs of 21 and 22 have no sentence that becomes false. In treeB's examples/README.md only line 63 does (F1).

## Runs

- Repo tests on treeA: edition4.mjs all right; compare.mjs exit 0, nine parts, 0 differ.
- grid.cjs: 23,400 operand pairs, seven operations, 60 numbers from 0 to 2^64+1 (`shl` by at most 130): price from my own formulas of E4-b = evaluator = page, and T = the sentence: 0 differ. 10 rows met: mul 3600, divmod zero/short/funded 60/1692/1848, shl zero/natural 30/1770, shr, and, or, xor 3600 each.
- poss.cjs: 2,184 runs with W of 4 or 8 against the evaluator's `possible_widths`: 0 differ, 120 of them certified stops.
- rnd.cjs, my own generator: 450 programs, half of each edition, 2,243 runs (full, exact, one less work, one less construction, drawn work), each step's price, payment and rest, and the ending: 0 differ. 452 results at exact or drawn allowances, 898 stops for work, 443 for construction. 34 s.
- Browser: 19 examples at 1280 and 360 pixels, forward, back, to the end: no script error, no network request, no sideways scrolling. Edited documents and the limits as above.

**NOT RUN:** patches 01-05 as such, 10, 11; apply_more.py itself (only its patches, by git apply); all 288 choices; shelf 01-15 and the variants of 10 in the browser itself (engine only); Firefox, Safari, Windows, telephone; the 1 GB border at full size exactly (only with small limits); values alone filling 1 GB at full size; memory in the browser.
