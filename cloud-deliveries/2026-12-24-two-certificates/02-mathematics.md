# The mathematics

INFERENCE where nothing else is said. Both of my proofs are also checked by Lean, in `Shelf4/Refute/Meaning.lean` and `Shelf4/Squares/Meaning.lean` of patch 1.

## A. Every step follows, so nothing satisfies the formula

A clause is a pair (p, q) of finite sets of variables: p those that stand in it plainly, q those that stand in it with a not. A choice a of true and false makes it true if a is true on some v in p or false on some v in q. So (∅, ∅) is never true, and

> (1) (p, q) is false under a exactly if a is false on all of p and true on all of q.

**One hint.** Let (p, q) be false under a and let the clause (d, e) be true under a. By (1) a true literal of (d, e) isn't in (p, q). Put d' = d \ p and e' = e \ q: a is true on some v in d' or false on some v in e'.

- d' = e' = ∅: impossible.
- d' = {v}, e' = ∅: a(v) is true, so (p, q ∪ {v}) is false under a.
- d' = ∅, e' = {v}: a(v) is false, so (p ∪ {v}, q) is false under a.

**One step.** Suppose a satisfies all clauses before number k and not the clause C = (p, q) of step k. Begin with (p, q) and go through the hints, each of them a clause before k. The two cases with one literal keep "is false under a", so when the first case comes there is a contradiction. Hence a satisfies C.

**All steps.** By induction a solution of the formula satisfies each step up to the first empty clause, which nothing satisfies. So there is no solution. ∎

*Needed:* hints before k; at most one literal left; a clause without literals is reached. *Not needed:* that C is new, that hints are all used, that the literal left over isn't known already, a bound on the variables, or anything about the steps after the first empty one.

**As numbers.** Sets are numbers, by binary digits. d \ p is d xor (d and p). A number r ≠ 0 has one digit 1 exactly if r and (r − 1) = 0.

**The author's proof** (SOURCE: THEOREM.md of 0660) is the same argument with one list of literals and a mask of the true ones; it is right. The author asks more than needed: a hinted clause that is satisfied already is refused, a literal standing twice in a clause counts as two, and the contradiction must come at the last hint. That turns away some right evidence, never lets wrong evidence through.

## B. One evaluation decides an identity, and squares are never negative

Terms are (c, e), c a whole number, e a list of exponents. Let P be the polynomial, W the list of (w, q), and L the list of all terms of P − Σ w·q² *before* anything is collected: the terms of P, and for each (w, q) and each ordered pair of terms (c, e), (c', e') of q the term (−w·c·c', e + e').

**Numbers for exponent lists.** Fix h ≥ 1 and t = 2h − 1. Let N(e) = Σ eᵢ·tⁱ. If the exponents in q are below h, those of e + e' are at most 2h − 2, so below t. Thus N(e + e') = N(e) + N(e'), and digit i of that number in base t is eᵢ + e'ᵢ. The exponents of P are asked to be below t.

**Lemma.** Let L be a list of pairs (c, m) with Σ|c| < B and Σ c·Bᵐ = 0. Then Σ c·f(m) = 0 for every function f into a commutative ring.

*Proof,* by induction on a bound for the m. Let c₀ be the sum of the c with m = 0. All other summands are divisible by B, so B | c₀. But |c₀| < B, so c₀ = 0. What is left is B·Σ c·Bᵐ⁻¹ = 0 over the pairs with m ≥ 1; divide by B, and use the induction for m − 1 and f(m + 1). ∎

**The check.** The program puts xᵢ = 2^(s·tⁱ), so that a monomial becomes B^N(e) with B = 2ˢ. It tests P = Σ w·q² there, and that Σ|c| over P plus Σ w·(Σ|c| over q)² is below B. This is at least Σ|c| over L. Now take f(m) = Π xᵢ^(digit i of m) at any point x of any commutative ring. By the lemma P(x) − Σ w·q(x)² = 0.

**Never negative.** In an ordered ring w·q(x)² ≥ 0 if w ≥ 0. So P(x) ≥ 0. ∎ The real numbers are such a ring. The complex numbers aren't, and there x² can be −1.

*Needed:* the bounds on the exponents (without them x·x³ and y² share a place in base 3: `checks/plant.py` shows the false yes), the bound on the coefficients (2·1 = x at x = 2), weights ≥ 0.

**The author's proof** (SOURCE: FORM-AND-PROOF.md of 0662) collects the coefficient of each monomial from a list K of keys and compares it. It is right; the point that needs care, that a cancelled monomial must be in K, is seen and checked. It is stated for fractions; the program would bear the same for real numbers.

## What neither shows

A no says nothing about the claim. For A there is right evidence for every unsatisfiable formula (resolution is complete); that isn't proved in Lean. For B there isn't: Motzkin's polynomial. That is a known theorem, which I neither proved nor checked by machine.
