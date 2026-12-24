# What I read as the other reader

SOURCE where a file or a run is named; the verdicts are mine. Nothing here was read by a person.

## 0609: every right certificate gets its yes

**PASS. The missing converse is there, the counterexample is right, and so is its own allowance.** My eight wishes ([02-WANTED.md](02-WANTED.md), pushed before I opened a Lean file) against its theorems, every definition unfolded:

| Wish | Its theorem | |
|---|---|---|
| 1, 2: each yes, both ways, on any value | `sat_any_iff`, `unsat_any_iff` | as wished. "Some run" on the left, any allowance and schedule |
| 3: what the second yes says | `contradiction_sound` (from 0596) | as wished |
| 4: no solution, so a certificate below 2^m | `inconsistent_has_combination` | as wished, with the bound. A true elimination: one column at a time, for any rows |
| 5: only these answers | `sat_any_return`, `unsat_any_return` | as wished, for each kind by itself |
| 6: an allowance that is enough | `enough_sat`, `enough_unsat` | as wished, and more: exact prices as formulas |
| 7, 8: the earlier formula fails, in a run | `reader_grant_cuts` | as wished: a run with that allowance is cut, b = 0 being the least |

**I didn't trust its words.** Two of them carry everything: `dot` (what an equation says at x) and `combine` (what the marked rows add up to), both recursions. I defined both anew with sums, division and remainder only, and proved that they agree (`Shelf4/Rows/Plain.lean`, 71 lines). The audit now states wishes 1 to 6 in my words, with `dot` and `combine` nowhere in the statements.

**The counterexample, on the evaluator itself**, with the shelf's program:

| n, m | Earlier formula, work and construction | End | Needed |
|---|---|---|---|
| 1, 1024 (0609's) | 840,500 and 336,200 | stopped, work ran out | 2,557,772 and 554,563 |
| 1, 657 | 539,560 and 215,824 | stopped, work ran out | 1,155,617 and 234,536 |
| 1, 207 | 170,560 and 68,224 | stopped, work ran out | |
| 1, 206 | 169,740 and 67,896 | `linear.1(⟨⟩)`, enough | 169,538 and 26,429 |

So the formula is wrong much earlier than 0609 says. Its report counts only the shifts in *construction* and finds the end at 658; it says itself that this needn't be the first. Among the questions of its form *work* runs out first, from 207 equations on (found by halving, INFERENCE that it stays so in between).

**Its own allowance** is right and generous: 128·(n + m + 10)·(4 + (m + 1)(b + 6)) says 815,281,920 for n = 1, m = 1024, 319 times the need in work. It grows with m as the need does, only its factor is large. Nobody needs a closer one now.

**What I left out of the series:** `GrantCounterexample`, `GrantFailure` and `ExistenceControls` (133 lines). They built here and say what they claim. But they refute a formula that no page contains any more. They stay readable on its branch.

## 0605: not read

It doesn't come onto the shelf ([01-LIST.md](01-LIST.md)), so I read its report and its table only. It is still true that nobody has read its proofs.

## The joiners' own lines

| Whose, which | Verdict |
|---|---|
| **proth-and-parity**, `Math.lean`: `proth` generalised, `period_le_nonzero` without a premise | **PASS.** I did the proof by hand: every divisor p > 1 of n has 2^e < p, two of them multiply to more than k·2^e + 1 as soon as k ≤ 2^e + 1. Where k is odd or a < n is nowhere used. Right as the README says it |
| the same, `Program.lean` without `mul`, renames, removals | **PASS.** The audit compares the program with the shelf's file whole; the rest is seen by the kernel |
| the same, 45 lines of `Audit.lean` | **PASS for 16**, taken over word for word. **Replaced for 17:** they had one direction only, and left `dot` as the author's word |
| the same, `check.py` | The idea of `SAME` is right and now covers every program of edition 4 on the shelf. The ten faults are in, in the form of the joined check |
| the same, both pages, both `find.py` | 16: **PASS**, two sentences on prices went. 17: rewritten, see below |
| **honest-rivals**, the clean network proofs | **PASS.** `Meaning.lean` (380 lines) was `Shelf4/Meaning.lean` once more, but for one name. It is gone, and all other files build on the shared one with that name exchanged |
| the same, `Pins.lean` | **PASS.** All words written out, each with a true and a false case; both directions follow. Kept as it is |
| the same, the program case by case | **PASS.** The three outcomes of two free wires are (0,0), (0,1), (1,1), and the two cases cover them. It takes the network as this program does |
| the same, the three sentences and the page | **PASS, two sentences changed.** Sentence 1: I did the argument again; only `add` makes a number longer, by one digit; the sum for 65 to 127 digits is 26,216. Sentence 2: both programs were by one author. The power inside program 16, by another, pays 69,428 work and writes 1,016 lines on the same numbers, so the sentence stands |
| **count-flow-shelf**, `Sieve.lean`, `Proved.lean` | **PASS.** `Alive n p k` says what stands before p's turn; `alive_end` with n ≤ p·p, `alive_square` for striking from p·p on: the proof that one learns. N = 0, 1, 2 by themselves |
| the same, the program of 19 and the three changes of `run.py` | **PASS.** The changes let a catalogue row name a folder in a folder, nothing else |
| the same, its program for edition 3 | right on all runs, but by the same author as the program that it is compared with: see [04-CLAIMS.md](04-CLAIMS.md) |
| **good-for**, `run.py`: equations as `110=1` | **PASS.** The first digit becomes the lowest, the right side the digit after the last unknown; a wrong number of digits is refused |
| the same, `one-by-one` | **PASS**, and used for 17 |
| **proofs-joined**, `Any.lean` from `loop_shape` on, `Content.lean`, `Bridge.lean`, the table and faults of both `check.py`, the example on 10 and the sign on 12, the guard's line on `Decidable`, the kept reader | **PASS.** `everyRun` has the form of the input as a conclusion, not as a premise. Two `Decidable` instances of one statement never differ, so the exception opens nothing |

Not read here: the lines that `last-lines-four` marks as its own. They are on the edition, not on programs or proofs of the shelf.
