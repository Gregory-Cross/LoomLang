# Expectations, written before opening the proofs, the checker source or the check scripts
Time: 2026-12-23T10:44:19Z. Read so far: the brief, REPORT.md, PAGE.md, TABLE.md and the edition page.

## What must be true
1. answer.0 only if the offered list is a monic integer polynomial of degree at least 1 and equals an exact product of at least two factors, each monic of degree at least 1.
2. answer.1 only if the input is monic of degree at least 1, p is one of 2, 3, 5, 7, p divides every coefficient below the leading one, and p^2 does not divide the constant term. A zero constant term must fail (p^2 divides 0). With shift 1 the test applies to exactly F(x+1).
3. answer.2 only if, for every listed prime, the product of the listed factors equals F modulo p, each factor is irreducible modulo p, and the sets of degrees reachable from the full multiset (repetitions kept) meet only in 0 and n. Rows for an empty list of primes must not give answer.2 at degree 2 or more. Degree 1 may be accepted with no rows.
4. No other output counts as a positive answer. Refusal, an unmatched call and a stop must be told apart from it.
5. Pure integer forms: no two spellings of zero may lead to different verdicts.

## Cases I expect to be missed
- Minus zero or another sign spelling; Eisenstein or the product comparison fooled by a non-canonical integer.
- Leading zeros after the monic term, so a wrong degree; the modular factor's own leading term.
- The constant factor 1 in a modular list or in a factorization; a factor of degree 0 in the degree sum.
- Modular coefficients at least p (not reduced), so that an "enumerated" divisor test misses.
- Half-degree bound: floor(d/2) must be included; a square of an irreducible quadratic (degree 4) and a product of two cubics (degree 6) test it.
- Degree limit six applied to the whole target, not to each factor alone.
- Negative numbers modulo p: residue of a negative number whose size is a multiple of p.
- Degree 1 polynomials: x is irreducible; no false refusal claimed on the page.
- Empty list of modular rows, or fuel zero returning a success default.
- Wrong kinds: a primitive on a wrong kind returns none silently; that none may be compared and land in an else branch which accepts.
- The page does not name the irreducible polynomials that have no certificate (degree 4 with all primes splitting and no shift, degree above 6).

## Price
Row prices of the edition; the twelve triples of TABLE.md should reproduce exactly. A polynomial bound in degree and digits holds only with bounded row count and p at most 7. Trial divisors up to degree 3 modulo 7: 7+49+343 = 399, each with a remainder of about 12 coefficient steps, so roughly a million work at degree 6 modulo 7.

## What would make me RETURN it
An accepted false claim (any one); a refusal or unmatched call reported as success; a price formula beaten by one input inside its stated scope; a proof step that is false for the program as built; page text claiming more than the program does.
