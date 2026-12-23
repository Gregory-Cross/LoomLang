# How to show that an integer polynomial cannot factor
We check monic polynomials: leading coefficient 1, positive degree, integer coefficients. Irreducible here means no two positive-degree factors over the rationals. It is not a statement about factoring over complex numbers.

## A certificate that it factors
x²−1=(x−1)(x+1). Write the factors, multiply them, and compare every coefficient.
The checker accepts the factor argument only if both factors are monic and nonconstant and their product is exactly the offered polynomial.

## Eisenstein: a prime reveals a contradiction
For x²+2, choose p=2. All coefficients except the leading 1 are divisible by 2, but the constant 2 is not divisible by 4.
If there were integer monic factors, reducing modulo 2 makes their product x². Both factors must have zero constant modulo 2, so the original constant would be divisible by 4. Impossible.
A standard primitive-polynomial argument (Gauss's lemma) transfers this to rational factors.
The checker tests p and each divisibility; no factor-search result is assumed.

## A prime can give a different proof
x²+x+1 modulo 2 has value 1 at both 0 and 1. It has no linear divisor, hence no positive-degree factorization in F2[x].
A monic integer factor cannot lose its leading term modulo a prime, so it would remain a positive-degree factor. None exists.
The checker tries every monic possible divisor up to half the degree and computes its remainder exactly; no trusted declaration that the reduction is irreducible.

## Sometimes one prime isn't enough
Let G=1−7x²+3x³+x⁴.
Modulo 2 it is (x+1)(x³+x+1), with irreducible degrees 1 and 3.
Modulo 3 it is (x²+1)², with irreducible degrees 2 and 2.
The cubic has no root in F2; the quadratic has no root in F3.
A factor of a quartic may be chosen with degree 1 or 2. Modulo 2 only 1 is possible; modulo 3 only 2.
There is no degree that works for both, so G is irreducible over Q.
No single prime could have done this. The discriminant of G is 33489=183². If G were irreducible modulo an odd prime p, raising to the p-th power would move its four different roots around in one cycle. A cycle of four changes the sign of the product of the root differences. But that product is ±183, a nonzero number modulo p that the p-th power leaves alone. Impossible, and p=2 is settled by the factors above.
(The similar polynomial 1+5x²+3x³+x⁴ has the same factors modulo 2 and 3, yet it stays irreducible modulo 7, so there one prime is enough.)
The checker checks the full products and every factor's irreducibility before using degree subsets.

## A harder example: x⁴+1
No prime makes this reduction irreducible: in characteristic 2 it repeats a linear factor; for odd p all its roots appear in a quadratic extension because p²≡1 mod8. Even degree-2 possibility survives every unshifted prime.
But replace x by x+1:
    (x+1)^4+1 = x⁴+4x³+6x²+4x+2.
Now Eisenstein with 2 works. Substitution x↦x+1 is invertible and preserves factorization.

## Reading the checker
Supply coefficients in increasing degree order and a certificate kind: factor, eisenstein (prime and shift 0/1), or mod (prime, list of factors, repeated for more primes).
It returns answer.0 for an accepted factorization, answer.1 for accepted Eisenstein, answer.2 for accepted degree exclusion.
It accepts only primes 2,3,5,7 and modular target degree at most six in this educational checker.
A refusal doesn't mean a polynomial factors. The method is incomplete: x⁴−x²+1 is irreducible, but no certificate of these kinds exists for it. Modulo 2, 3, 5 and 7 it always splits into two quadratics (modulo 2 and 3 a square), and neither it nor its shift by 1 passes Eisenstein's test. A fuel or host stop proves neither conclusion.
