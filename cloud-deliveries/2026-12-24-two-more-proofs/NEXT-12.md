# What would program 12 take?

With 06, 08, 09, 10, 11 and 13 proved, 12 is the last checker of the shelf without a proof. All of this is INFERENCE from its page and `program.json`; nothing was tried.

**The program** is the largest: 53 definitions, 2,599 sites (11 has 36 and 1,424). Reading it is the known part. `Shelf/Meaning.lean` covers it, also the definitions by rules; `Shelf/Loops.lean` covers comparisons and rows. New: its lists are linked pairs, not tuples, and its integers are cases with a sign, so it needs lemmas once for both. Helpers whose answer isn't used by a yes can stay closed, as `strong` in 13 and `nonplan` in 11.

**The statement.** If a run says `answer.1` or `answer.2`, the polynomial f of the question has whole coefficients, last one 1, degree at least 1, and f = g·h with g, h over the fractions is impossible unless g or h is a constant. Lean's core has `Rat`; a polynomial can be a list of `Rat`. Constants must be allowed as factors, or the statement is false.

**The mathematics is the work**, since Lean's core has no polynomials:

1. Polynomials as lists over whole numbers, over fractions and modulo p: sum, product, degree of a product.
2. Gauss's lemma: a factorisation over the fractions gives one over the whole numbers, with last coefficients 1. Both kinds need it.
3. Kind 1: Eisenstein's criterion, and that replacing x by x + 1 keeps factorisations. With 1 and 2 this is short.
4. Kind 2: division with rest modulo a prime; so an irreducible polynomial that divides a product divides a factor; so the factors modulo p are unique. Then the degree of a true factor is a sum of some of the certified degrees, for each prime at once.
5. That the program's search is complete: a polynomial of degree n without a monic divisor of degree 1 to n/2 can't be split.

**Way** (PROPOSED): two packages. First 1 to 3 with `answer.1`: a theorem with a sentence of its own, and it shows whether the lists are the right form. Then 4 and 5 with `answer.2`. I expect the mathematics to be several times that of 13 (73 lines) and of 11 (302 lines), and the reading about that of 11. Mathlib has all of 1 to 4, but it would end the rule that this folder needs nothing but Lean's core; that would be the owner's decision. My lean: don't, because the check from nothing in two or three minutes is worth more here.

**Before any proof** freeze the statement on `Rat`, and test with x² + 4 (no yes of kind 1 with the prime 2, although it has no factors), 1 − 7x² + 3x³ + x⁴ (needs two primes) and 2x + 2 (last coefficient not 1: no yes).
