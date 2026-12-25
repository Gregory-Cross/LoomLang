# A certificate for a monic integer polynomial

A **yes**, under a proved soundness theorem, means the submitted evidence
rules out every factorization into two positive-degree monic integer polynomials.
By Gauss's lemma this also rules out a proper rational factorization of a monic integer polynomial.

A **no** means that this submission did not establish that claim. It may
have the wrong prime, wrong lifted factors, too small a modulus, an invalid
certificate, or a real factor. It does not itself prove reducibility.
No answer (resource stop or interruption) is a separate outcome.

For example, x²+1 has no real root and cannot factor into rational linear
factors. For x²-1 a factorization is (x-1)(x+1). In the latter case, supplying
a real factor is positive evidence of reducibility; a refused certificate alone is not.

The proposed method checks factorization modulo a prime, lifts the factors
to a sufficiently large prime power, then checks every eligible subgroup.
A bounded true factor must occur among them.
The larger elementary coefficient height uses integer evaluations instead
of complex roots, and requires larger modulus evidence.

**Today's standing:** generic finite-field division, Bézout and irreducible
prime lemmas are kernel checked. The original raw source theorem was conditional;
new source correspondence and exact bound work must be separately checked.
No claim that a modified checker is installed, universally proved or run.
