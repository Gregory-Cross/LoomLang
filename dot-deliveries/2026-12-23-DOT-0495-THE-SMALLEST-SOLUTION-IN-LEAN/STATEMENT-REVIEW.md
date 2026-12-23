# Independent statement-only review (0495)

Inspected the definitions and theorem statements of `Skeleton.lean` only, not the proof bodies or implementation. Snapshot SHA-256:
`51fe9a56d673230a0fd7f24044a9981220b464690d4c955c443068751c85877a`.

**RETURN on this snapshot** for the invariant; the small-case recurrence agrees with the conditional main theorem.

## Statement in words

For natural numbers d and a0, `floorBound` asserts a0² < d < (a0+1)² (thus d is a positive nonsquare, at least 2, and a0 is the integer square root). Starting with (m,z,a)=(0,1,a0) and (p,q,r,s)=(a0,1,1,0), the recurrence computes successive regular continued-fraction convergents. The pair (r,s) represents the preceding convergent. `hit` asks whether p²−d q²=1. The main theorem `smallest` assumes a supplied index n where hit holds and asserts there is no earlier hit (as a hypothesis). For any positive-denominator natural-number solution (X,Y) to X²−dY²=1, it concludes simultaneously q_n ≤ Y and p_n ≤ X. No primality or coprimality hypothesis is imposed on X,Y, nor needed for such solutions. This is the positive Pell equation only. The trivial solution (1,0) is outside the requested comparison.

The main theorem does **not** establish that any such n exists for every positive nonsquare d, or that a concrete implementation stops or accepts only that input domain. Its hypotheses can be met by a separately certified first hit; applying it to an actual loop requires correspondence of the loop and its stopping index. It does not independently certify the general existence of positive solutions. It also does not assert exact machine resource use. These are limits of the statement, not a claim that the file was meant to prove each stronger proposition.

## Counterexample to auxiliary invariant

Take d=2, a0=1, n=0. The floor hypothesis 1<2<4 holds. The state is (m,z,a,p,q,r,s)=(0,1,1,1,1,1,0). Two last invariant conjuncts fail:
- m p−d q = −2, but −z r = −1.
- p−m q = 1, but z s = 0.

The complete quotient corresponding to the current convergent is the *next* (m',z'), with m'=z a−m and z'=(d−m'²)/z. Replacing m,z in those two identities by m',z' gives identities that hold in every reached state in the four finite tests below. This repair suggestion is not a general proof.

## Independent integer checks

Used Python integer arithmetic and isqrt, initial determinant p_0 s_0−r_0 q_0=−1, each step checking the division (d−m'²) by z is exact before proceeding. Evaluated the signed norm p²−d q² through the first +1, without relying on Lean or a purported example result.

| d | a0 | first index (zero based) | p | q | successive norms |
|---|---:|---:|---:|---:|---|
| 2 | 1 | 1 | 3 | 2 | −1,+1 |
| 3 | 1 | 1 | 2 | 1 | −2,+1 |
| 7 | 2 | 3 | 8 | 3 | −3,+2,−3,+1 |
| 61 | 7 | 21 | 1766319049 | 226153980 | −12,3,−4,9,−5,5,−9,4,−3,12,−1,12,−3,4,−9,5,−5,9,−4,3,−12,1 |

The two repaired identities were checked at every visited index in these examples. As separate checks on actual Pell candidates, exhaustive enumeration of 1≤Y<q with integer square-root testing of dY²+1 ruled out smaller positive denominators for d=2,3,7. No exhaustive lower-denominator scan for d=61 was run; its first-convergent-hit status was checked, not universal minimality among all integer candidates. The examples cannot establish the universal theorem.
