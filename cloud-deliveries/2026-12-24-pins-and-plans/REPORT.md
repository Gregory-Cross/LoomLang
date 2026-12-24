# The pins, the agreement, the second planner, one sentence

- **A. The guard of the proofs: `guard-final.patch` PASS. `pins.patch` PASS only with [a/names.patch](a/names.patch)**, which is mine. Without it four of my wrong files got a yes.
- **B. A failure as an agreement: PASS.** Take `AGREEMENT.patch` as it is. Nothing else became an agreement.
- **C. The second planner and writer: PASS WITH NITS as a second writing of the emitter's plan. It is not independent of the emitter.** Keep the writer, not `checker.py` beside it.
- **The sentence: dot/0598 is right.** The theorem is true, but one of its ends is "stuck". A new line for both lists: [sentence/E4.patch](sentence/E4.patch), [sentence/E3.patch](sentence/E3.patch).

Written 2026-12-24T13:18:37Z, after everything else here was pushed. SOURCE, run here on Linux, unless marked. Lean 4.34.0.

## Still open

1. **`names.patch` needs a reader who isn't me:** 20 lines net, of them 10 rules and the rest four planted faults.
2. **For the team:** fingerprints as the guard and the pins as the text to read (my lean), or one of them?
3. **For the team:** the writer of C in the repository? Before that: the number of open calls as an argument, readable lines, and a page of about 40 lines on how a compiled program is laid out.
4. **`fingerprints-and-guard.patch`** of the guards-last-lines branch holds the first guard, which fails from nothing (INFERENCE, from its text). Use `fingerprints.patch` with `guard-final.patch`.
5. Code that runs during a build can change compiled files. No check in the same folder closes that.
6. NOT RUN: Windows; a real pair of runs for B; any compiled C.

## A. [a/READING.md](a/READING.md)

| Passed with `pins.patch` | With `names.patch` |
|---|---|
| a proof file defines `LoomE3.ShelfDouble.program.enters`; the pin then reads that and not the edition's `enters` | noticed |
| a proof file defines `Pell.start` outside `LoomE3`; the pin on program 10 then speaks of another first state | noticed |
| a false theorem past the kernel in `Shelf.lean`, which nobody gave to `leanchecker` | noticed |
| a proof file rewrites the audit during the build | noticed; a changed compiled file isn't |

- From nothing with one thread: both pass. The folder's own faults with my patch: 46 of 46.
- Fourteen honest files pass. One is refused, a helper with the name `same`; the reason is plain.
- None of today's proof files uses any of these ways.
- **A shorter way exists already:** the fingerprints, a second process that reads the finished statements as data. Their author couldn't run them with Lean; I did. 38 theorems, 0 moved, 5 s, and they notice every weakened statement of mine without a rule about names. They don't look at axioms or proofs, and don't say what a statement means.

## B. [b/READING.md](b/READING.md)

- 720 pairs with the evaluator's record on one side: only the same whole record with both exits 0 is an agreement. A failure against a result, other names, a stop before the failure, an early end: never.
- The two comparers say the same wherever both can be asked. `a1_compare.py` still needs its word for a frozen failure; I gave it one for this test only.
- If both sides show the same wrong payload, that passes, as a wrong result did before. The comparer checks the order of the lines, not their content.
- Nit: the kept test has no whole comparison in which both sides end early together. One line, in the reading.

## C. [c/READING.md](c/READING.md), by a subagent; I checked its main sources

| Rule that decides the plan | Page |
|---|---|
| operands left to right, a shared site is two visits | E4/EDITION.md:107 |
| a call of itself in last place is a jump; the order of release | DESIGN.md:1497, E3/EDITION.md:85 |
| which calls are handed over, and their groups | **half:** the page says "may" |
| the cells of a frame and the numbers of the rows | **none** |
| how large the tables are | **none** |

- Thirteen slips in the emitter's plan: the writer noticed all, the emitter's own checks nine, the one-start checker twelve (for the other it can't judge), the walk alone none. **Nobody noticed: none.** One slip is allowed by the page, so a no means "look".
- With 130 open calls in place of 64 it refuses nine right texts. One number mends that.
- **Price of the writer:** 619 lines in five files, under 1 s for both sets and 2.4 s for the emitter beside it. Each wished change of the printed text is then made twice. `checker.py` has 1,450 lines and answers for one start only.
- INFERENCE: a rule that the emitter means wrongly passes writer and checkers alike. Only runs beside the evaluator show it.

## The sentence. [sentence/READING.md](sentence/READING.md)

Edition 4, new: "**Every run ends, in one way only** (`run_exactly_one`, `Total`). Getting stuck counts too; it needs a program or input that isn't admitted." 144 signs, 137 before. Edition 3: 185, 183 before.

Lessons: a pin is read with the names that are there, not only with the signs; and an honest file of a common kind (`deriving Hashable`) showed that my own first rule was too wide.
New ideas: PROPOSED (1) `plants.py` as a kept list of wrong and honest proof files for every later guard (reference/lean) · (2) fingerprints for the public list of theorems, so that a page and its theorem can't drift apart unseen (THEOREMS.md) · (3) the page on the layout of a compiled program, from which somebody who hasn't read the emitter writes the next planner (compiler/m2).
