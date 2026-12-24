# Eight things that could come next, three orders, and what to stop

PROPOSED throughout; sizes are SOURCE where a branch is named, else INFERENCE. "Session" is one delivery branch. Hours are from its first to its last commit, so a lower bound. Product lines are those that ship; tests come on top, by experience 1 to 2.5 lines for each.

## What the card supposed, and what I found instead

1. **"Programs with rules" compile already**, if some rule always fits. Only rules that may fit nothing are refused, and that patch is written and read twice.
2. **"No fixed bound on nested calls" is worth nothing while the record is on.** At depth 800 the record has 1 GB, at the present bound about 11 GB. It belongs behind the record on request.
3. **The proof about calls is there** (text-theorem-four, edition 3, no other reader yet). Rules and edition 4 remain.

## The eight

| | What | What a user gets | Size, by comparable work | Waits for | What it would close off |
|---|---|---|---|---|---|
| 1 | **Rules that may fit nothing** | programs 07 and 14, so every program of the shelf compiles; 30 of 30 starts the same here | written: 143 product lines, 327 of tests; 3 sessions, 2 readings | the freeze of edition 4; a run on Windows if Windows counts | nothing. Every compiled image gets a new fingerprint |
| 2 | **Record on request only** | answer and price 29 to 58 times sooner; the graph on 42 points in 0.9 s instead of 47. If only the disk is the trouble, packing the record is enough: a tenth or less | trial: about 10 lines. Finished, INFERENCE: 100 to 200, and as many tests; nearest work, a faster line writer: 12 lines, 4 sessions. The least certain size here | a decision what the short output says (my proposal: answer, price, ending, fingerprint of the start document) and which form is the normal one | nothing, if the full record stays available for every run and stays the form that is compared. If it doesn't, the one check that needs no proof is gone |
| 3 | **No fixed bound on nested calls** | without a record, 600,000 waiting calls in 2.3 s in place of 2,600 | a larger number: 2 lines, tried. No bound but memory: the last change of this place took 84 product and 120 test lines, 2 sessions | 2 | little. The proof takes the bound as a given number D, so D may be large but must be named |
| 4 | **The proof: rules, edition 4, from the start document** | the translator leaves the list of what must be trusted, for all programs | 2,000 to 2,500 lines of Lean. Choices took 1,065, calls 1,386; four sessions so far, each about half an hour to forty minutes between commits | the freeze; a reader for what is there | freedom to change the translator quickly: each new form of text needs its own piece of proof. A translator that improves programs would need far more |
| 5 | **Linux as a first-class thing** | anybody can compile and compare, from a clone | the script is there: 139 lines, 66 of tests; 5 sessions; page written. The checks of the finished file on Windows, about 2,100 lines, have no counterpart, and I would not build one | the owner's yes to the page | nothing. But two systems to keep, unless one of them is named second |
| 6 | **The memory limit, compiled** | a run says how much it needed at most, and stops at the same place on every machine | 185 product, 120 for the list, 410 of tests by an estimate; a trial meter of 30 lines agreed in 60,939 checks. Evaluator 163 lines, written | the owner's answers (next-editions names five), then an edition | **the one real closing door.** The moment when a value is let go becomes part of the meaning. A compiler may then never keep a value longer for speed, unless it counts as if it had not |
| 7 | **Whole numbers below 0, compiled** | programs without pairs for signs | 1,700 to 2,900 lines with tests, by a count against edition 4 (2,458) | five choices of the owner; an edition | the answer to x/0 and what the old subtraction does; both are hard to take back |
| 8 | **Work saved, price unchanged** | a) with record: 14 to 45 % of the time, same bytes, by writing each line once. b) without: names compared once, not at each step. c) a loop answered by a formula, its price by a proved formula | a) one line tried, a real one perhaps 30; a similar patch of 12 lines lies finished on `review-of-faster-records`. b) INFERENCE 100 to 300. c) not sized: no work like it | b and c: 2, else nobody would see them. c: a proof for each kind | the price then no longer tells what the machine did, only what the rules ask. DESIGN §20.31 allows a change only with a checked proof |

**For 8c there is a beginning nobody has named so:** for programs 16, 17 and others the exact price of every input is proved as a formula (`E4-shelf`). An answer found in any way, with a proof that it is the program's, could be given with its right price and no run at all.

## Three orders

| Order | Steps | For whom it is right |
|---|---|---|
| **A. Reach first** | 1, 5 (the page), 2, 3, 8a and b | for somebody who wants to do mathematics with Loom now, on searches that are too long today |
| **B. Certainty first** | 4 with another reader, 1, 2 with its own small statement, then the runtime | for somebody who wants to show an answer to a stranger and say exactly why it can be believed |
| **C. Language first** | 7, 6, then 1, 2 and 4 for the edition that comes out | for somebody who thinks the language itself is not yet the one in which the mathematics should be written |

**My lean: A, with the reader of B beside it.** What counts is new mathematics, and there the record is what stands in the way: it takes 97 % of the time and grows with the square of the depth. The full record stays the normal form, a run without it says so, and one command makes it later. A's first four steps are small, two of them nearly done, and close nothing.

**The best argument against it.** Loom's one claim that others can't make is that an answer comes with every step laid open. A fast form without the steps is, for its user, just another slow programming language: 25 to 170 times slower than Python at bare computing. If most people then run only that, the project has given up what sets it apart, for a speed that is not its aim. Order B makes the claim stronger instead.

**What binds the orders together:** proof lines are written for one edition. Before 4 goes far into edition 4, the choices of 6 and 7 should be settled on paper, or some of it is proved twice.

**What would change my lean:** a problem that can't be written today speaks for C; an answer that must convince a stranger for B; if no problem is too long today, A has no purpose.

## What to stop

SOURCE for the counts: the files at 8ba9ad83; who uses what was found from the imports by a subagent, and I checked the two largest groups. *Stop* means: no more work, no more reruns; the files stay.

| Stop | Size | Why nobody would miss it |
|---|---|---|
| **The first compiler attempt ("milestone B")**: `compiler/src`, its fixtures, the build and oracle scripts beside it | about 12,600 lines | nothing that compiles a program today uses it. It has other prices. What it alone has: a reader for a written notation |
| **M1 outside its 16 shared reader files** | about 6,900 lines and 3,000 around them | its five test programs come from a packet that isn't in the repository |
| **The rerun of M1's 95 rows (G2)** at each milestone | 5 scripts and 5 runtime files | it repeats 36 known differences each time |
| **Editions 1 and 2 in compiled form**: no new repair, no rerun | 341 lines of the runtime, 95 MB of frozen tables | whoever starts something uses 3 or 4, and every program of 3 runs on 4 at the same price. This did cost work: three commits on 2026-12-23 alone repair refusals of edition 1 |
| **Ever finer checks of the finished Windows file** | about 2,100 lines, and most of the wait | not useless. But they check the step from C to machine code, which six compilers agree on, while the runtime, which holds all prices, rests on trials. **This one is the owner's: it means naming Linux the first system** |

`compiler/README.md` describes only the first attempt, so a visitor begins at the wrong end; that page should be the first thing changed. The check of fingerprints (`check_pins.py`) reads milestone B, M1 and G2 as well: leaving them unchanged costs nothing, moving them would.
