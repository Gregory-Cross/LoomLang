# EXPECTED · card 0313 · written 2026-12-23T05:19:01Z from the task, edition 3 and REPORT.md alone (proofs, scripts and program unopened)

## 1 Theorems that must hold
Let R = Q[X,Y,Z]; den(v) the polynomial that a canonical value v denotes.
- **SOS.** For *every* closed value v offered as (p, certificate): the checker returns 0 or 1 (no failure, no `none`), and returns 1 **iff** p is canonical, the certificate is a proper finite list of (weight, polynomial) pairs, every weight a canonical rational ≥ 0, every polynomial canonical, and p = Σ wᵢ qᵢ² in R, coefficient by coefficient. Consequence: p ≥ 0 on Q³ and on R³.
- **NS.** 1 **iff** all fᵢ, hᵢ canonical, equally many of both, and Σ hᵢ fᵢ = 1 in R. Consequence: no common zero in any extension field of Q (indeed any nonzero commutative Q-algebra), hence none in C³. The converse (a certificate exists if there is no zero over C) is Hilbert's theorem, not the checker's.
  With no fᵢ, the sum is 0, so refused.
- "0" must never be read as "p is not a sum of squares" / "there is a common zero".
- **Operations.** Canonical in ⇒ canonical out, denotation add/sub/mul/scale/eval; malformed ⇒ `pout.1`; eq = 1 iff same polynomial.
If "complete" is only claimed one way (accept ⇒ identity) then the other way must be reported as tested only.

## 2 One shape for each polynomial
Strictly monotone list of (exponent triple of naturals, canonical rational ≠ 0), zero = empty list, one end mark with empty payload. Rational: one zero (no −0, no 0/2), denominator ≥ 1 with gcd 1, sign stored in one place only. Naturals are canonical by the language. Then den is injective on canonical values and polynomial equality = structural equality. Each condition must be checked at each entry point, for the proposition and for each certificate part, *before* use. Nonstrict order is the likeliest slip (duplicate exponents), then −0, then 0/d.

## 3 Where it could go wrong
1. `none` (from get outside, or length of a non-tuple) compared or matched, giving an unexpected branch; a compare with `none` gives `none`, whose case is no order.k; an `else` arm is skipped for it.
2. tuple longer than expected passes when only `get` 0..k−1 is used: needs `length`.
3. list cells with payload of extra fields; cells of a choice of another name and equal number.
4. truncated subtraction used as difference of signed numbers, or gcd run with zero.
5. multipliers fewer/more than equations; a zip which stops at the shorter list.
6. weight checked ≥ 0 by numerator only, while the sign sits elsewhere.
7. unmatched call: the run ends in a failure, which a harness could misread. Failure must be neither 0 nor 1.
8. merge that adds equal exponents without dropping zero sums.
9. a malformed later certificate item hidden behind an early exit (accept only allowed at the end).

## 4 Attacks to run (reference evaluator, own judge with Python Fraction dicts)
Wrong arity at every place; naturals for tuples and the reverse; foreign choice names; −0, 0/2, 2/4, denominator 0; reordered, repeated and zero terms; negative weight; compensating double errors; permuted squares and permuted (f,h) pairs (right, must be accepted); h's permuted alone (wrong unless the sum still is 1); empty square list with p=0 (accept) and p≠0 (refuse); Σ = −1; extra or missing multipliers; thousands of random right and wrong certificates. Planted faults: the program with a check removed must make the harness report an accepted falsehood.

## 5 Predictions
Checkers sound; if a slip exists it's most likely in an unpriced corner (a refusal of a legitimate empty case, or a failure instead of 0 on some malformed value). The deepest-risk part is the borrowed fraction library (gcd by repeated subtraction? then price is linear in the size of the numbers, which would limit use). Multiplication by sequential shifted merges: about s·t·(number of merges) comparisons, so C of a square of t terms ≈ t³ in the worst case, t² log t possible.
Motzkin: M = x⁴y²+x²y⁴−3x²y²+1 ≥ 0, not SOS; (1+x²)M is a sum of squares; since 1+x²>0, M ≥ 0 on R³. That (1+x²)M ≥ 0 gives M ≥ 0 is a hand step outside the checker.

## Added 2026-12-23T05:29:11Z, after reading PROOFS.md
The author's format asks for weights > 0, not ≥ 0 (section 1 above guessed ≥ 0). That's a documented choice; the judge in e3.py follows it and counts true certificates with a zero weight apart.
