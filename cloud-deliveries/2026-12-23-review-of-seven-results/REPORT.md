# Review of seven mathematical results

Written 2026-12-23T09:34:09Z, after all parts were pushed.
Six readers worked apart from each other, one for each group. Each wrote EXPECTED.md before opening the author's proofs and checks. The verdicts are mine: I read the six reviews and repeated some decisive points (listed at the end). Numbers without a source here are INFERENCE and stand with their scripts in the part named.

## Verdicts

| Result, commit reviewed | Verdict | Use it for | Correct first |
|---|---|---|---|
| 0329 cycle types in Lean (0d45ed4e) | **PASS WITH NITS** | the settled proof of the theorem; `witness` gives the permutation without a search | nothing |
| 0330 matchings (cf62eb9f) | **PASS WITH NITS** | checking a supplied largest matching, or that no matching covers the left side | 13 test inputs; a dead link |
| 0331 price bounds (7ae29f32) | **PASS WITH NITS** | a price bound for one start, if the start is admitted | four texts; two wrong refusals |
| 0332 integers and fractions (9984198f) | **PASS WITH NITS** | exact arithmetic in edition 3, copied into a program | rename ten definitions before joining both; say how to call them |
| 0338 page on linear systems (5f7f9f89) | **RETURN** | the checker: yes. The page: not yet public | the first command fails; see part 5 |
| 0339 primes (5e188662) | **PASS WITH NITS** | certificate checker and public example | 30 test inputs; four places in the texts |
| 0342 real roots (7270d0d4) | **PASS WITH NITS** | checking the number of distinct real roots, small degrees | 18 test inputs; one wrong table row |

**No reader got a false claim accepted by a delivered program.** The faults lie in texts, instructions and tests. In 0330, 0332, 0339 and 0342 the authors' tests miss guards or faults whose loss lets a false claim through. The missing inputs are supplied.

All seven patches pass `git apply --check` on their branch. Delivered folders stay as they are; a patched copy needs a new folder and new digests.

## Still open

1. **Joining the libraries of 0332** needs a decision: which of the two gets new names.
2. **0331: one reader of the document for both checkers.** A fault there is seen by neither. A second, separately written reader with the check of admission is missing. The rule proposed at the end of its report has no general proof yet.
3. **0339: three damaged programs** are neither proved harmless nor broken ([open_cases.txt](6-primes/open_cases.txt)). That other damaged programs are harmless is an argument with finite checks, no formal proof.
4. **Thibon's paper (2001)** was opened by nobody here. The proof of 0329 doesn't use it.
5. NOT RUN: the authors' test scripts (by rule), compiled programs, Windows and macOS, the observer linked-exact except in 0338, draft edition 4, a Lean checker not written by Lean's authors, the installation of the packages in the patched page of 0338.

## 1. Cycle types, 0329 ([review](1-cycle-types/REVIEW.md), [the proof on one page](1-cycle-types/HOW-THE-PROOF-GOES.md))

**The statement says what the theorem says, for repeated parts too.** For every n > 0 and every list of positive parts with sum n, in any order, the function `witness` gives a permutation of 1..n whose cycle lengths are these parts with their multiplicity, with inv = maj. It leaves out n = 0, where it is trivial. The reader restated the theorem in Lean with separate definitions (a permutation as a function, inv over pairs, maj over descents, cycle type as the number of places on m-cycles) and derived it from 0329, n = 0 included ([Own.lean](1-cycle-types/Own.lean)).

**The build.** All 155 modules compile with Lean 4.19.0. The axioms are propext, Classical.choice and Quot.sound, which are Lean's usual three. No trusted shortcut was found, by text search and by a walk through all constants. Every module passed a second time through Lean's kernel, the part that checks each proof step. Planted: three changed definitions and a false lemma stop the build; a `sorry` shows in the axioms.

**Against the short proof.** It is the same idea and the same permutation. The points on the line |2x−1| become a table of keys, so 0329 needs only whole numbers. In return it reflects the permutation and rebuilds the inverse from signs. On paper the short proof is much shorter; in Lean the gap is smaller.

Nit: the final theorem needs 148 of the 155 modules; the texts don't say so.

## 2. Matchings and real roots, 0330 and 0342 ([0330](2-matchings-and-roots/0330/REVIEW.md), [0342](2-matchings-and-roots/0342/REVIEW.md))

**Both proofs are right,** compared line by line with proofs written beforehand. The special cases are covered: empty sides, a vertex used twice, S empty; repeated roots, roots at the ends, constants, the zero polynomial, negative leading coefficients.

**Attack with false claims.**

| | Tried | False claims accepted |
|---|---|---|
| 0330 | every graph with both sides ≤ 2 with all certificates in a stated box; all 658 with larger side 3; random ones to 6×6: 3,915,596 runs | 0 |
| 0342 | every nonzero polynomial of degree ≤ 3 and height ≤ 2 on 49 pairs of ends, 152,880 runs; all rows in a stated box; odd values; degrees up to 7 | 0 |

The oracle for roots uses Descartes' rule and halving, not a Sturm chain. With one test taken away, the same searches found 529 and 144 false acceptances.

**Each guard taken away** (34 and 47 changes). The authors' tests miss these that matter for truth:

| Without | Accepted | Author's tests |
|---|---|---|
| 0330: edge test, dense form | "the empty matching is largest" on one edge | no refused test uses the dense form |
| 0330: edge test, second kind | "no complete matching" on one edge | none depends on it |
| 0342: A > 0 | "x²+1 has one real root" | A was set to 0 only where the identity fails anyway |
| 0342: last coefficient not 0 | "the zero polynomial has no root" | none |
| 0342: both lengths in the identity | "x²+x+1 has two roots", "x²+1 has one" | none |

REPORT.md:35 of 0342 gives the zero polynomial "exact count 0". It has infinitely many roots, and the program rightly refuses.

## 3. Integers and fractions, 0332 ([review](3-integers-and-fractions/REVIEW.md))

**Wrong shapes.** All 24 public functions, at least 11 wrong shapes at each of 51 argument places, through the command and called directly. All ran on the reference evaluator, and every one gave the documented refusal. 25,233 right calls against Python: no difference.

**Six prices by hand,** written before the runs, all equal the evaluator's ([HAND-PRICES.md](3-integers-and-fractions/HAND-PRICES.md)).

**The smaller factor** is right for zero, equal factors and negative numbers: a proof, full boxes and random values to 600 bits. The price is the same in both orders, except between 0 and a positive number: 9·0 costs (250,20), 0·9 costs (223,18). The harmonic table and the count 1559 of 8128 are right.

**Correct before use.** Edition 3 has no import, so one copies definitions. Ten names, `mul` and `add` among them, stand in both libraries with different content, and the ones in the fraction library have no guards. There `mul` of a wrong shape by zero gives a plausible zero. The patch says how to call the libraries and names the ten. Four more inputs are needed for guards of the two fraction checks.

## 4. Price bounds, 0331 ([review](4-price-bounds/REVIEW.md))

**Three wrong bounds?** The reader wrote 24, each shown false by a run: lower end too high, upper end too low, a wrong inner row with a chain that fits it, a missing branch, another program's proof. Both checkers refuse all, for the fitting reason. So do they for 10,538 false claims made from right proofs. On 20,000 random programs of the reader no bound was false.

**What the two share.** The price rules are separate: each of 28 faults planted in one kernel was noticed by the other. Both use one reader of the document, one check of the proof's form, the same loop over the table, the same limits and the assumption that the start is admitted. Four faults planted in the shared reading of the document gave false bounds that both accepted. Kernel B is the earlier reviewer's `own.py`, changed only by limits and a stricter test of the schedule; I compared the two files.

**Does the text promise too much?** Mostly not; "conditional" stands at the top. Three points: the "independent concrete peer model" uses kernel B's own tariff; the control "reserved parameter" fails for another reason than its name says; and without their numbers the 10,000 programs are only 21. Two admitted border cases are REFUSED instead of UNKNOWN; the second patch corrects this.

## 5. The public page, 0338 ([review](5-linear-systems/REVIEW.md), [diary](5-linear-systems/DIARY.md), [each sentence](5-linear-systems/SENTENCES.md))

**The mathematics, the checker and the prices are right.** 73 of 80 sentences are true, 4 unclear, 3 false. The false ones are all about the commands.

**Why RETURN.**
1. FIRST-EXAMPLE.md:62 and :80 fail when followed. The visitor copies the folder, it already contains example.start.json, and the tool refuses to overwrite it. If the visitor has put in a system of their own, the next command silently runs the old start. The screen then says "contradiction" for a system that has a solution.
2. FIRST-EXAMPLE.md:45-47: the evaluator "must already exist", and the way to it may take over half an hour. The browser playground opens the same starts with nothing to install and gives the same answers and prices.
3. run.py:9: the limit of 8 MB stops every 5×5 system that was tried.

**Would I show it as the first example?** Yes, after [0338.patch](5-linear-systems/0338.patch). The opening is good: one sees within a minute what a certificate is, and that a refusal proves nothing. The patch puts the browser first, then the visitor's own system with a rule for finding a certificate, then complete commands for Ubuntu. They were run literally in empty folders, except the installation of packages.

Most corrections of the earlier review are in, the false sentence about the record among them.

## 6. Primes, 0339 ([review](6-primes/REVIEW.md))

**The earlier corrections:** four are done and right, two partly, one is openly left out. The reason given for g < n holds only for draft edition 4; in edition 3 that guard alone isn't needed for truth. The program is byte for byte that of 0319, and all 17 fresh rows were reproduced with W, C and events.

**Which damaged checker still passes all tests?** The reader made 13,499 programs with one change each and ran them on the 320 inputs. 10,983 are noticed. Of the 2,516 others, **51 accept a false statement**, 131 differ in another way, and 2,334 showed no difference in the answer. Examples:

| Damage | Accepts |
|---|---|
| the last test lets a power greater than 1 pass | 9 is prime |
| the doubling step of the power is off by one | 4 is prime |
| a+b = n gives 1 instead of 0 | 6 is prime |

The author's eight wrong models are formulas in Python, not programs, so they couldn't find these. The guards are now well tested; the arithmetic below them is not. [EXTRA-TESTS.jsonl](6-primes/EXTRA-TESTS.jsonl) has 30 inputs that see all 182 differing programs. The undamaged program gives the right answer on each.

**Attack:** no composite accepted, for all certificates in a stated box with n < 26 and 65,534 aimed ones.

## What I repeated myself

The whole Lean build and the reader's restatement, with their axioms (0329). The failing first command (0338). The ten names (0332). The bytes of the program of 0339 against 0319, and of kernel B against its origin. By hand: 9 "prime", and two of the false claims about roots. That each patch applies. The reference evaluator was built from the locked sources, and its record of suite b14 has the expected digest.

Lessons: replay a page in the folder that the visitor will really have; damage the program itself, not a formula for it, and see which test notices; a wrong certificate tests a guard only if everything else in it is right; two checkers are only as separate as the part that reads their input.
New ideas: PROPOSED: run the damaging tool (`6-primes/faults.py`) on every public checker and publish the list of unnoticed faults; run the command blocks of each public page by a script (`5-linear-systems/replay5.py`); a second document reader with the admission check for 0331; allow half-lines in 0342, where the count is already right; order the points of 0329 the other way round, which would save the reflection.
