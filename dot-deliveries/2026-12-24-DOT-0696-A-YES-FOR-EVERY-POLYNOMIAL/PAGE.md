# A certificate for a monic polynomial

A returned natural 1 means that the polynomial in the question is not
a product of two monic integer polynomials of positive degree.
Here "smaller" means degree at least one and strictly less than the original.
For monic polynomials Gauss's lemma gives the same conclusion over fractions.
The leading coefficient is 1; a common coefficient divisor greater than 1
cannot occur. Nonmonic polynomials and content factoring are outside this program.

The six fields give n, prime p, exponent a, positive and negative coefficient
packs, and a tuple of lifted factors (degree, packed coefficients).
The checker computes M=p^a, its packing radix and the proved coefficient
bound H; M must exceed 2H. The factors must be distinct and irreducible
modulo p and their lifted product must equal the original modulo M.
It checks every positional subgroup whose degree is at most half of n.
A genuine smaller factor must be among these groups after centering.
Its evaluation would divide the original evaluation, contradicting yes.

A 0 or a refusal means this evidence did not show irreducibility.
It does not mean the polynomial has a factor; a genuine factorization
is its own positive evidence. An interruption or no answer is separate.

For example, x²+1 is monic and irreducible. Modulo 5 it has two distinct
linear factors, x+2 and x+3; lifting and checking their centered values
can certify irreducibility even when the chosen prime alone cannot.
The old program 12 has restricted primes, shifts and degree for its
second kind of evidence. This program uses an arbitrary prime in its
mathematical domain, but larger evidence may exceed practical limits.

Standing: the actual changed E4 raw Runs -> no proper monic integer
factor theorem is kernel checked in Lean core4.34, with no additional
mathematical premise. This is a soundness theorem, not completeness,
not a general solver, and not a guarantee that every grant completes.
