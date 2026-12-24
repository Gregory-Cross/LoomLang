# Fractions, and an allowance for program 13: read

## Verdicts

| | Delivery | Verdict | What may be said in public |
|---|---|---|---|
| A | fractions, 0647 | **Take, mended.** All ten definitions are right and their prices exact. But the theorems spoke of the library alone, not of a user's program; a wrong kind of value looks like a division by 0, and the page kept silent about it; and the text was a quarter longer than it need be | "Nine small definitions compute with fractions in edition 4. By its written rules it is proved that they are right in every program that has them unchanged, together with the ten for negative numbers." |
| B | allowance for 13, 0646 | **Take the theorem, with a short formula.** It holds for right and wrong certificates alike, and assumes nothing that would have to be proved. **Leave the claim that the common file turns a program's text into a bound:** it adds up one body for given values, and every loop is still proved by hand | "For program 13 a formula says how much allowance is always enough, whether the certificate is right or wrong, if its rows have the right length and hold only 0 and 1. That is proved." |

Not to be said: that prices of fractions are proved for users' programs; that B's method works for any program; that a run fits a machine's time or memory. 0646's title says "three more allowances", but it proves one, as its report says.

On the signed library I took the verdict of `for-visitors`: take the definitions, mend the rest. My patch for A stands on its patch p.

## Open

1. **The owner's two questions**, below.
2. **My own lines need a reader:** the three files in `Shelf4/Fractions`, `Shelf/Code/Price/Allowance.lean`, both entries in the audits, the new page. Lean has checked the proofs; that the statements say what the pages say, only I have read.
3. **Later deliveries build on the two.** 0651 has 0647's twenty definitions in its program, but calls only four of the signed ones. 0650 says that it has a smaller bound for 13, and one for 09. I read neither beyond that. The new fraction definitions keep names, arguments and answers; only `rawAddFrac` is gone. If 0650 holds, its bound for 13 may replace the files of patch v before they go in.
4. `option.0(⟨⟩)` keeps its two meanings. An answer of its own for "no such fraction" would be better, and is cheapest now, before more programs use it.
5. The base is a stand-in: `third-reader` and `for-visitors` aren't installed, and edition 4 isn't frozen.
6. **NOT RUN:** Windows; a browser; a person as visitor; `check.py --fresh` with the patches in (the tree was built from nothing in a new clone, and `check.py` passed there); the whole old list of planted faults with the patches in; patch u with other choices of q to t than all or none.

## The owner's questions

| Patch | Question | My lean |
|---|---|---|
| u | May visitors get a page and a file with which their programs compute with fractions? | yes |
| v | May the page of program 13 say how much is always enough, for 1800 more lines of proof and two more minutes in the check of that folder? | yes, but look at 0650 first |

How, needs and tests: [INSTALL.md](INSTALL.md). Both together give the tree `52de2a969f3f345693ec29e1a4f56c710bd02e8c`. Visitors meet A from the front page, *Write a program* and *Negative numbers*, and B on the page of program 13.

## What was found

Reasons and all numbers: [READING.md](READING.md). What I wanted before opening them, pushed first: [FREEZE.md](FREEZE.md).

| | Result |
|---|---|
| A against Python's `Fraction` | 7000 answers in 1000 questions, 0 wrong |
| A's prices against the proved ones | 105 of 105 exact; one unit less stops the run |
| B, nonsense of the right form | 120 of 120 runs got an answer with the proved allowance |
| B, what is left over | at least 47 % of the work and 38 % of the construction in all 1503 questions of the search for the worst case; the dearest has 3 rows of 31 places |
| The definitions in the proofs | those of the files that a user runs, compared by Lean's kernel with a reader of my own |
| All Lean of both, from nothing | builds, no `sorry`, only Lean's three axioms |
| `E3-shelf` of main | from nothing passed; 38 of 38 planted faults noticed |
| My planted faults in the two deliveries | 10 of 10 in Lean, 6 in the evaluator's copy, all noticed, after I replaced two that changed no meaning and one that wasn't really planted |

**What a visitor would have tripped over in A:** 1/2 divided by a plain 3 gives the same answer as a division by 0; and a divisor "minus 0" gave a fraction with denominator 0. The first is now on the page, the second is mended and proved.

**Three definitions fewer to read:** `rawAddFrac` dropped, `fracSub` and `fracDiv` joined to `fracAdd` and `fromTwo`. 148 sites in place of 200, at nearly the same price.

**The new theorems for A** use Lean's own rational numbers: `fracAdd` of the forms of x and y returns the form of x + y, and so on. They also take fractions that aren't in lowest terms.

**B's formula** had eleven lines. The new one has one, is proved from it, and is about a fifth larger: k · (25B + 20 · bits(4B + 4) + 62) work, with k = (n + 3)(2^m + 3m + 4) and B = bits(max(6, n, m, 2^m, d)).

**Half the lines for the next program:** read each body at its true price, so that no single charge is left to check, and state the induction over a loop once. [sketch](sketch): one loop of 13 in 26 lines in place of 51, accepted by Lean, after 40 lines that all loops share. Tried on that one loop only.

**With the patches in**

| | Result |
|---|---|
| `E4-shelf` | 168 files passed; 5446 theorems on Lean's three axioms at most; no old fingerprint moved |
| `E3-shelf` | 86 files passed; 3936 theorems, the same |
| New planted faults | 6 of 6 noticed; one named a definition that isn't there at first, was mended and run again |
| Commands on the pages | 569 as printed, 0 not |
| New test of fractions | 1411 as Python says, 0 not; 3 planted faults noticed |
| A visitor (a subagent) | two programs of its own, no failed run; seven gaps in the page, now closed ([VISITOR.md](VISITOR.md)) |

Lessons: before you count a planted fault as missed, ask whether it changes the meaning at all: exchanged operands of an equality or a product don't.
New ideas: PROPOSED (1) state theorems on numbers with Lean's own `Rat` and `Int`, which says "right, reduced and unique" in one line (reference/lean) · (2) for every bound that comes out of a proof, look by computer for a one-line formula above it and let Lean prove the difference (allowances) · (3) `Rounds.lean` as the common start for the allowances of 11 and 20 (reference/lean/E3-shelf)
