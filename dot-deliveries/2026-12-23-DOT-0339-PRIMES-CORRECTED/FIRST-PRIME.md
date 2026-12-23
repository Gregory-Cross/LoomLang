# Checking a proof that a number is prime
SOURCE (educational example, corrected from 0319 and the peer review).
A prime is a whole number greater than 1 whose only positive divisors are 1 and itself.
Thus 1 is neither prime nor composite; 2 is prime.
To demonstrate that 15 is composite, give the factorisation 3×5.
An incorrect factorisation does not show that 15 is prime.

## A certificate for 7
The special leaf certificate proves 2.
For any n>2, write n−1 as a product of primes; each factor needs its own certificate.
Use one row per distinct factor q, with its multiplicity k and exact quotient t=(n−1)/q.
Find an integer g with 1<g<n such that g^(n−1) leaves remainder 1 modulo n,
but g^t does not leave remainder 1 for any of the listed q.
For 7, choose g=3, with 6=2×3. The quotients are 3 and 2.
The remainders are 3^6 mod 7=1, 3^3 mod 7=6, and 3^2 mod 7=2.
For 3 use g=2 and factor 2, whose certificate is the leaf.
The children cannot be skipped: a composite factor might conceal an untested prime.
The multiplicities must reproduce the complete product n−1; none can be missing.

## Why this works
INFERENCE. Let d be the least positive exponent for which g^d has remainder 1.
Such a d exists; g has an inverse because g^(n−1)=1.
Dividing n−1 by d with remainder shows d divides n−1.
If d<n−1, some prime q divides (n−1)/d, hence d divides (n−1)/q.
The q test would then have returned 1, which is forbidden.
Therefore d=n−1. Its first n−1 powers are distinct invertible nonzero residues,
so every nonzero residue modulo n is invertible.
A divisor strictly between 1 and n would not be invertible modulo n.
Thus n is prime. At every child the number is smaller, and the proof ends at 2.
Finding a certificate is distinct from checking one: someone must first factor n−1.

## Reading the result
SOURCE. Loom assigns each computed step two prices, work and construction
(the number of newly formed logical cells, not machine memory).
The run stops if its allowance runs out; this proves neither primality nor compositeness.
A successful prime certificate returns prime.0 with an empty payload.
A successful factor pair returns composite.0. Empty evidence returns unknown.0.
Bad evidence returns truth.0 or sometimes option.0, neither a positive conclusion.
The symbols are the current graph's output, not general mathematical labels.

## A larger example
SOURCE (peer review, section C): the draft E4 checker was run on the fixed example
27×2^56+1 = 1945555039024054273. Its factor list for n−1 is 2^56×3^3.
The peer reports W=5,257,178 and C=50,966, a complete record of about 25 MB.
This number is the peer's reported valid demonstration, not a maximum.
Its full witness and record were not among the inputs here: our independent run is NOT RUN.
This page is about educational integer arithmetic and certificates, not cryptography.

## Try your first certificate
Use the Linux E3 evaluator built by the bound 0302 workshop, and this packet's p2.json.
From this packet's directory, set E3 to that binary path:
```sh
E3=/absolute/path/to/build/evaluator
ulimit -v 1048576
"$E3" DOT0319/p2 ordinary program-stdin "$(wc -c < p2.json)" < p2.json > p2-record.jsonl
```
The final line is the public conclusion; the preceding lines include the paid steps.
Expect prime.0(⟨⟩), total work 189, construction 15.
The packet's capture-p2.jsonl.gz is the actual complete Linux reference record.
For the other tests, see RUN.md. Never treat a timeout as a positive result.
