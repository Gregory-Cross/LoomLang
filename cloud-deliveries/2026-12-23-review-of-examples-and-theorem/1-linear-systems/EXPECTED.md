# EXPECTED, reader 1, result 0317

Written Wed Dec 23 07:03:42 UTC 2026 after reading REPORT.md, PROGRAM.md, the two program graphs and one start document; before PROOF.md, FIRST-EXAMPLE.md, the author's checks, logs and expected values.

## My own statements, derived from the graphs
Input (m,n,A,b,cert). A signed value is signed.0(a), meaning a, or signed.1(b), meaning -b.
Input is *well formed* if m,n are naturals, A is a tuple of m tuples of n signed values, b a tuple of m signed values, and no signed.1(0) occurs.

- S (solution). If the run returns solution.0(empty), the input is well formed, cert = certificate.0(<d,x>), d is a natural > 0, x is n signed values and Ax = d b over Z. So x/d solves Au=b over Q.
- K (contradiction). If the run returns contradiction.0(empty), the input is well formed, cert = certificate.1(y), y is m signed values, yA=0 and yb is not 0. So Au=b has no solution over Q (nor over any field extension of Q, nor over Z).
- R (refusal). Any other returned value (truth.0 or option.0) means: malformed input or invalid certificate. It says nothing about solvability.
- W (work stop). Nothing about the system or the certificate. The purchased prefix only.
- C (completeness). With enough grant each well-formed input with a valid certificate is accepted, and each well-formed solvable system has a certificate of the first form, each unsolvable one of the second (Fredholm over Q).

Proof idea: every loop runs over an index i from 0 with compare(i,bound); invariant p-q = partial sum; all loops end since rows/vecok have fixed the lengths before. Every primitive on a wrong kind returns option.0, every analysis of a value of another choice without an else returns option.0, so no malformed value can reach the literal: the literal is only behind truth.1 branches.

## Edge cases, my prediction
- m=0: A=<>, b=<>. Each <d,x> with d>0, len x = n is accepted. Contradiction is never accepted (0=0).
- n=0, m>0: A has m empty rows. Solution iff b=0; contradiction by y with yb not 0.
- signed.1(0) refused everywhere (A, b, x, y). d=0 refused. d signed refused (none).
- Ragged matrix, also in the last row or the last entry only: refused, before the certificate is read.
- A common denominator that is not reduced (d=2,x=2 for x=1): accepted; correct.

## Where I expect risk
1. The page: overstating ("Loom proves"), refusal read as "false", cost not explained, no mathematics of interest.
2. The scalar program decides ax=b with a in {0,1}: that is a triviality; as a first example it may show nothing.
3. The answer says nothing of *which* system: must be tied to the input bytes.
4. Refusal has two forms (truth.0 and option.0): the page should say it.
5. Multiplication by repeated addition: cost is exponential in the length of the numbers.
6. Name "contradiction" for "no solution over Q": must not be read as over R/N; over R also right.

## Checks and pass criteria
- C1 own interpreter of the graph, against an own exact oracle (integers): all small systems of an explicit bound; verdict equal on every case; counts by verdict all nonzero.
- C2 malformed inputs by random mutation of valid documents at each depth: accepted iff the oracle, which decides from the plain value, says valid.
- C3 drop or flip each guard, one at a time: the search must then find a wrong acceptance (or I prove the guard redundant).
- C4 real reference evaluator built from the regular source: the author's starts and my own; same result, W and C as my interpreter.
- C5 the page: carry out each command; list each stop.
