# Review of 0368, binomial sums with certificates

Written 2026-12-23T12:16:23Z (clock).

**Verdict: PASS WITH NITS.** No stated claim was found false. No false claim is accepted: 0 of 64,792 runs, and the
accepted set of every graph was read off exactly. The nits are about what a "1" is evidence for, one missing zero case,
and test inputs that don't notice 83 losses of a guard, each of which would let a false claim pass.

## What can be relied on, and for what

**The paper theorem, for all n** (INFERENCE, checked line by line; SOURCE for the finite boxes in truth.log).
The lemma and the eight rows of the table are right. For each family the termwise equation, D > 0, B > 0 on the range,
the lower and upper edge, terms outside the range, and the first value were checked by hand and by exact fractions.
Together they prove the eight sums for all natural parameters, with the zero cases named in finding 2.

**One run that returns 1** (SOURCE: graphs.log). The run isn't about one n. It never evaluates a binomial, a row or an n.
It compares coefficients of polynomials in N and k (and m, r), so what it shows holds for all n at once:
- the submitted numerator solves the equations (1) that are written into the graph;
- the submitted denominator and the factor Q of the right side are the fixed ones, so Q = 1.

It doesn't show: that the equations belong to a binomial sum, the range, the edges, D and B nonzero, the first value.
These rest on the paper alone. The author says this in CHECKER.md and MATHEMATICS.md, but see findings 1 and 2.

**The program graphs** (SOURCE). All 12 delivered graphs were read symbolically. All 469 guards, in order, are exactly
those derived anew from the table: length, kinds, code, two base fields, D, all rows of (1), and Q. Hence
"returns 1 if and only if these equations hold" is an argument about the graph, not a sample (INFERENCE from graphs.log
and the edition's rules).

**Prices** (SOURCE: prices.log). The site formula and both bounds hold, also well beyond the author's sizes.

## Findings, by weight

1. **A "1" says nothing about the right sides of the three direct families, and the base fields certify nothing** (NIT, wording).
   - The rows have rank equal to the number of unknowns in all 12 graphs (1, 3, 6 or 10). So each graph accepts one
     certificate only, in padded forms (p+u, q+u). It is a comparison with a fixed answer, not a choice among proofs.
   - The base fields are compared with constants 1,0 or 0,1. MATHEMATICS.md says that a 1 proves "certified denominator and
     base/claim coefficients". No sum at the first n is computed anywhere in the run.
   - The direct families have no input for the claimed right side. The graphs for the full and the partial alternating sum
     are the same but for one literal, the code 3 or 7. One claims 0, the other (−1)^h C(N−1,h). Neither value is in a graph.
     Smallest example: "the full alternating sum is 5 for all N ≥ 1" can't be submitted, so a 1 doesn't refute it either.
   - CHECKER.md calls base1 = 1 the "smallest nontrivial" sum. For the full alternating family that sum, at n = 1, is 0.
   Correction: patches/0001-what-a-one-shows.patch.
2. **Missing case in MATHEMATICS.md** (NIT): partial alternating sum with N = 0 and cutoff h ≥ 1. The text treats N = 0 only
   with h = 0, and h > N only for N ≥ 1. Smallest example: N = 0, h = 1; the sum is 1, not 0. No stated claim breaks, since
   the formula is stated for N ≥ 1. In the same patch.
3. **The author's inputs miss 83 of 124 necessary guards** (NIT, tests; mutants.log). Each guard was replaced once by its
   accepting continuation.
   | guards | cut | noticed by the author's inputs | not noticed |
   |---|---:|---:|---:|
   | factor Q of the right side | 59 | 1 | 58 |
   | coefficients of D | 17 | 8 | 9 |
   | length, code, base0, base1 | 48 | 32 | 16 |
   | rows of (1), one at a time | 97 | 0 | 97, all redundant |
   | kind of each lane | 248 | 0 | 248, all redundant |
   All 124 of the first three rows are unsound losses. The smallest: without guard Q 0 the row graph accepts
   "row n adds to 2·2^n" (false at n = 0); without Q 1 it accepts "row n adds to 2^n (n+1)" (false at n = 1).
   The panel tries only Q 10, and only for the row sum. The four price graphs get no wrong input at all.
   In 24 of the 83 the graph is one of these four. The reference evaluator confirms all 83: 1 with the loss, 0 without.
   **For the tests:** guard-tests.json holds one input per missed guard; the answer must be 0 for each.
4. **Redundant guards** (remark). A single lost row of (1) never matters, since the others still force the one solution.
   The kind guards never matter, even all at once: a wrong kind makes a later sum or comparison none. Without them the row
   run costs 3953/177 in place of 4707/235, and the alternating run 397/23 in place of 583/37.
5. **The 200 wrong numerators are one test per family** (NIT, wording). Each adds 1 to 25 to the same lane. For the squares
   the other two coefficients, the only nonzero ones, are never changed. My inputs change them; none passes.
6. **Right certificates can be refused** (as the author says, no fault): 216 runs with D and P multiplied by the same number
   (such as −2k/2N) return 0. A 0 therefore says nothing about the identity.

## Expected gaps that aren't there

- Poles: D is a fixed input. All-zero D with all-zero P, the vacuous 0 = 0, returns 0. B is positive on the range.
- Outside the range (k = −2, −1 and beyond the upper edge) the telescoping holds with the zero extension.
- n = 0, n = 1 for the moments, n < max(0, r−m) for Vandermonde, n < r for the hockey stick: right as written.
- Signs: no subtraction in any graph. Negative terms are moved to the other side.
- False claims that hold first and fail later: Q with every pair of coefficients, and numerators that are right on N = a and
  k = a for a = 1 to 7 (or N = a, N = a+1, k = 1). All return 0 (the numerators in the row graphs of degree 2 and 3).

## Coverage

| Script | What was run | Result |
|---|---|---|
| truth.py | ratio, difference, D, B, telescoping at 12,955 exact points (n up to n0+30, Vandermonde n0+6, m ≤ 6, r ≤ 12) | 0 faults |
| | 1,960 normalised and 1,500 direct sums against the right sides (n to 30 or 24) | 0 faults |
| graphs.py | all guards of 12 graphs against fresh equations; 11 planted literal faults | 12 right; 11 seen |
| attack.py | 64,792 inputs, own verdict by exact fractions and sums against the graph | 0 false accepted |
| mutants.py | 469 single losses, 12 joint losses of all kind guards | as above; the 124 accepted false claims are the planted faults of attack.py's comparison |
| prices.py | 296 logged runs replayed (result, work, construction), 30 of them natively; W and C one short | 0 differences |
| | own generator: equal to the 12 graphs; then 72 sizes (degree to 8, Q to 40), 1,512 runs, padding to 20,000 bits | formula exact; 0 over a bound |

Accepted in attack.py: 8,228 runs, all true: the valid ones, padded pairs, and Q or D pairs of the same value. Refused with 0:
false terms, zero denominators, wrong right sides, codes, bases, lengths. Answer none: every wrong kind in a tuple of the
right length (2,576 runs) and an input that is no tuple. The boxes: all D lanes 0..2 with the first numerator pair 0..5
(Vandermonde 0..1 and 0..3); squares and row degree 1: all three pairs 0..3; each Q pair alone 0..3, every two Q pairs 0..1;
codes 0..9 with bases 0..3; 2,500 drawn changes per graph with values to 2^200.

Prices: the largest share of the bound was 0.471 for work and 0.465 for construction. PRICE.md gives no exact price, and says so.
One exact statement can be added (PROPOSED, holds in 1,008 accepting runs): steps paid = 1 + M − 2·(guards) − lanes.
Row, q = 0, no padding, beyond the author's sizes: degree 4 costs 15191/678 and degree 8 costs 212597/8647 (17,801 sites).

Also checked: 88 output bindings and the frozen panel hashes agree with the files.

## NOT RUN

The author's scripts. The cited literature (no network). A second run of the discovery with a computer algebra system.
The capture archives. Physical memory and output sizes. A change of several rows of (1) at once.

Run: `LOOM_TOOLS=<tools> LOOM_EVAL=<evaluator> python3 -B attack.py <author's folder>`, the same for the others;
mutants.py also takes NATIVE=1 and INPUTS=<file>. Each finishes within half a minute, with at most two processes.
