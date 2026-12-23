# How to check a prime without searching for divisors

A prime has no positive divisors except 1 and itself. A certificate gives
someone else a short check, instead of asking them to trust that we searched.

**Example: 7.** Start with 7−1=6=2×3 and the number 3.
Compute the remainders when dividing powers of 3 by 7:

- 3^6=729 has remainder 1;
- 3^(6/2)=27 has remainder 6, not 1;
- 3^(6/3)=9 has remainder 2, not 1.

We also certify 2 (the starting prime) and 3. For 3−1=2 use 2:
2² leaves remainder 1 modulo 3, and 2¹ leaves remainder 2. Its child certifies 2.
Every claim is smaller until we reach 2. Every prime factor and its multiplicity
must be checked; otherwise the product test fails.

Why this works: the remainders of successive powers must repeat only after
n−1 steps if these checks succeed. That means all n−1 nonzero residues modulo n
have multiplicative inverses. A proper divisor of n would have no inverse.
So n is prime. See PROOF.md for the full argument and its assumptions.

**Example: 15 is not prime.** Give 3 and 5, both strictly between 1 and 15.
The program checks 3×5=15 and returns `composite`. Giving 4 and 5 instead
fails the certificate; that failure alone does not say 15 is prime.
No certificate at all returns `unknown`, not `composite` or `prime`.
A malformed input, a false witness or a spent allowance establishes neither.

In edition 3, Loom does not yet have multiplication or division. Our program
builds products by doubling and addition; it reduces a remainder below n
after each addition. It squares and combines powers in binary, so computing
large powers does not require constructing the gigantic integer first.
The coming edition 4 draft uses multiplication and quotient/remainder directly.
It checks the identical mathematical obligations, not a new theorem.

**Actual Linux example:** both evaluators completed the 7 certificate.
Edition 3 used 8,626 work and 630 construction units (630 logical cells);
edition 4 draft used 5,487 work and 359 construction units. These are exact
logical prices for the fixed programs and start, not wall-clock times or RAM.
Both produced `prime`, with the same result for ordinary and linked-exact
observations. No claim about the accepted compiler or Windows.

The two written programs are PROGRAM-E3.json and PROGRAM-E4.json. The exact
input certificates are in CERTIFICATES-01.jsonl. Use checker.py to generate a
complete start; see RUN.md for the pinned files, Linux replay commands, limits
and expected ledger checks. Start with the recorded p2 capture in `captures/`.
A run that reaches the time, stream, memory or work bound does not prove prime.

This is the Pratt certificate method (1975), a known mathematical result:
<https://epubs.siam.org/doi/10.1137/0204018>. It is an educational example
of checked arithmetic, not a claim of a new prime test, or cryptographic tool.
