# What I found in the two

SOURCE: read or run here, unless a line says otherwise. What I wanted before opening them: [FREEZE.md](FREEZE.md). Lean 4.34.0; the evaluator was built here from main at `9100b7f1` with the eight patches of guard-exit, SHA-256 `9100782e…`.

## A. Fractions (0647)

**The definitions are right.** 1000 questions, zero, signs and numbers of 200 digits first: 7000 answers, all as Python's `Fraction` says ([results/frac.txt](results/frac.txt)). 105 prices, compared with the numbers that Lean computes from the proved formulas: each is exact, and one unit less of work, or of construction, stops the run ([results/price.txt](results/price.txt)).

**The statements against mine**

| Mine | 0647 | |
|---|---|---|
| A1 one form | `canonical_unique`: two canonical pairs with equal cross products are the same pair | proved, but of pairs in Lean. That different pairs become different Loom values isn't stated. New: `fraction_inj` |
| A2 every pair of canonical values | the same, in cross products | proved. "Canonical" isn't needed: a denominator above 0 is enough, 2/4 works. The page forbids it without need |
| A3 zero divisor | `option.0(⟨⟩)`, if y is canonical | proved. **It isn't different from the answer to a wrong kind of value**, see 2 below |
| A4 making one | for each n and each canonical d | proved |
| A5 floor and rest | floor, 0 ≤ rest < 1 | proved |
| A6 comparison | the order of the cross products, with no condition at all | true also for denominator 0, where it says nothing about fractions: for 0/0 every comparison is "equal" |
| A7 price | exact, by a formula that repeats the recursion of the gcd | proved and right. Nobody can use it by hand |

**Two things mislead a user**

1. **The theorems speak of the library alone**, twenty definitions with `fromNat` as entry. The seven `program-*.json` that a user runs have a twenty-first, `main`. That their first twenty are the ones proved I checked myself (3). For the program itself, or for a user's own, nothing is proved. The reading of 0641 and 0644 found the same there and mended it. The theorems here are made in that way now.
2. **`option.0(⟨⟩)` means two things.** 1/2 divided by a plain 3 gives it, just as a division by 0 does, since Loom answers it for a wrong kind of value. The page doesn't say so. The new page does. PROPOSED, not done: an answer of its own for "no such fraction". 0651 already builds on the present form.

Also: a divisor ⟨minus 0, 1⟩ gave `option.1(⟨signed.1(1),0⟩)`, a fraction with denominator 0, and so did `fromTwo(1, minus 0)`. The page forbade minus zero. In the new file both give `option.0`, proved.

**What of its text could be shorter (7).** 200 sites in ten definitions; now 148 in nine.

| Definition | Now |
|---|---|
| `rawAddFrac` | dropped: it was one half of `fracAdd`, and its answer isn't in lowest terms |
| `fracSub` | joined: x + (−y), 10 sites in place of 33 |
| `fracDiv` | joined: `fromTwo` of the two cross products, 17 sites in place of 35. The sign, the 0 and the option come from there |

The price hardly changes ([results/price-old-new.txt](results/price-old-new.txt)): `fracSub` within 3 %, `fracDiv` 0.5 to 9.4 % more, `fracAdd` a little less. `wholeRest` could lose its last `normalizeFrac` too, since the rest of a reduced fraction is reduced. I left it, because then it would be the only one that needs lowest terms.

## B. Program 13 (0646)

**The statement is better than I expected.** For every question and every certificate of the right form, *right or wrong*, a run with the allowance that nobody interrupts returns an answer (`every_covering_grant13`). Nothing is assumed that would have to be proved: not that the run ends, not that numbers stay small, not that the certificate is right. The theorem is about the shelf's own program (3). *Right form*: G has m rows of n places, the witness is m and n numbers, `lower` has 2^m rows of n numbers, and all of them are 0 or 1.

| Mine | 0646 |
|---|---|
| B1 for every n, G, d, witness, lower | yes, also d = 0 and n or m = 0 |
| B2 a form that a small test can check | yes, `valid` in `allow_code646.py`. `run.py` checks G and d but not the evidence, so it lets more through than the theorem speaks of |
| B3 the common file | **less than its name in the task**: it doesn't turn a program's text into a bound. It reads one body *with given values*, takes a claimed answer and bound for each call, adds up, and lists what is still to prove. For loops it does nothing: each needs an induction by hand. The delivery says so itself. "A tool that adds up the price of a body" would be true |

**On the evaluator (6).** Each of 120 questions with nonsense of the right form got exactly the proved allowance: 120 answers, no stop ([results/13-nonsense.txt](results/13-nonsense.txt)): 11 kinds, among them d with up to 900 decimal digits, wrong choices, wrong rows, everything random. Used: 0.1 % to 50 % of the work, and at most 58 % of the construction.

**The worst case** ([results/13-worst.txt](results/13-worst.txt)): the right certificate is the dearest, since a wrong one is noticed earlier (INFERENCE from these runs; no theorem). In 1503 questions, among them every G with up to 3 rows of up to 3, at most **53 % of the work and 62 % of the construction** was used, at 3 rows of 31 places. For one row of 8 to 100 places it is about 50 %. Much is left over where 2^m is large beside n: 10 rows of one place use 0.3 %, because the first repeated or failed test ends the run.

**Outside the form** I tried ten kinds, such as numbers of 1200 digits, a missing list, a number for a row. The allowance was enough each time ([results/13-outside.txt](results/13-outside.txt)). That isn't proved.

**The formula couldn't go on a page:** eleven lines with 13 names. New and proved from it: with k = (n + 3)(2^m + 3m + 4), k · (25B + 20 · bits(4B + 4) + 62) work and k · (2B + 6) construction. That is about a fifth more than 0646's number, and at most 1.54 times it, on 741 sizes (computed, not proved).

`run.py` takes at most 10,000,000: enough for 40 places at 9 rows and 7 at 11 rows with 0646's number, for 39 and 6 with mine.

**0650 came while I read.** By its title and report it has a smaller bound for 13 and one for 09. I haven't checked it. If it holds, my short formula stays true, since it is larger.

**The next program in half the lines (8).** Most of each loop proof writes out every single charge and checks it. That is needless if the reading uses the true price: then no charge is left to check, and one sum has to be compared at the end. [sketch/Rounds.lean](sketch/Rounds.lean) (40 lines) has this and the induction once for all loops. With it the proof for `weight` takes 26 lines in place of 51, about two thirds of the letters ([sketch/Weight2.lean](sketch/Weight2.lean)); Lean accepts it. I tried this one loop only. Loops that make two calls in a round need `one_call` for two.

## Are the definitions the ones that a user runs? (3)

By a reader of my own, `checks/same.py`: it writes the program of a JSON file as a Lean term, and Lean's kernel compares the two (`rfl`). [results/same.txt](results/same.txt).

- `library.json` is the program of A's theorems. The first twenty definitions of all seven `program-*.json`, and of the two sums and the example with two lines, are the same twenty.
- `examples/13-code-distance/program.json` is the program of B's theorem, with all 38 definitions.
- With one literal changed, the comparison fails.
- 0646's formula in Python gives what its Lean definition gives on 150 sizes.

## Lean and the faults (4)

- All files of both that lead to the theorems, and what they stand on, built from nothing: 14 and 24 files, no `sorry`, at most `propext`, `Classical.choice`, `Quot.sound`. 0647 itself had taken its base from a cache; from nothing it comes out the same.
- `reference/lean/E3-shelf` of main: `check.py --fresh` passed, 46 files; `--faults`: 38 of 38 noticed.
- My ten faults in Lean, all noticed ([results/faults.txt](results/faults.txt)): prices one too small (three), a missing case (two), a bound one round or the entry too small (two), another program under the same name (two), a weaker word "canonical" (one). My first try at `fracSub` wasn't planted because of a space; it was repeated.
- Six in the evaluator's copy of the library. The first two that I tried changed nothing in the meaning (operands of an equality and of a product exchanged) and so weren't noticed. Then six real ones: all noticed ([results/frac-planted.txt](results/frac-planted.txt) has the last five).
