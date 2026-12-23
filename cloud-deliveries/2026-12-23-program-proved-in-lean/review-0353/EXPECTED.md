# Expected, written from PAGE.md alone (package 0353, Pell's equation)

Read before writing this: PAGE.md only. Not opened: PROOFS, PRICE, FREEZE, GLOBAL-BOUND, tables, panels, scripts, reader.

## What a correct checker must test
Input (d, x, y, mode, a0, period), period a nested list of (m, q, a).
1. a0^2 < d < (a0+1)^2, both strict. The strict left side excludes squares (so also 0 and 1: no a0 fits 0 < d with a0=0? a0=0 needs 0<d<1, none). Smallest admitted d is 2.
2. The period is not empty. For d=2 the only right evidence is one row (1,1,2).
3. Start state m0=0, q0=1, a0. For each row: m' = a q - m, written without a truncated subtraction (m' + m = a q);
   q q' = d - m'^2, written m'^2 + q q' = d; q' > 0 (follows from d not a square, but must not be assumed with natural numbers);
   floor: a' q' <= a0 + m' < (a'+1) q'. The floor of (a0+m')/q' equals the floor of (sqrt d + m')/q' since q' is a positive integer.
4. End: the FIRST row with q=1 is the last row. For the root of d: q=1 iff the period closed iff a=2 a0. So every row before the last must have q /= 1 and the last must have q=1. Without the first half, two periods pass; for odd L two periods look even, and a false "-1 has no solution" would pass. This is the dangerous fault.
5. Convergents computed by the checker, not supplied: p_(-1)=1, p_0=a0, Q_(-1)=0, Q_0=1; use a_1..a_(L-1), not the closing a_L=2 a0. One step too many or too few is a likely fault; L=1 is the edge (no step: p=a0, Q=1).
6. L odd: mode 0 wants (p^2 + d Q^2, 2 p Q) (or 2p^2+1); mode 1 wants (p,Q); mode 2 refused.
   L even: mode 0 wants (p,Q); mode 1 refused; mode 2 accepted, with x=y=0.
7. Mode exactly 0, 1 or 2; mode 3 or more refused. Mode 2 with x or y not 0 refused.
8. The answer for a refusal is distinct from every acceptance, and a stop from both.

## What a complete theorem has to say
- Soundness mode 0: (x,y) is the least pair of positive integers with x^2-dy^2=1 (least y, equally least x); mode 1 the same for -1; mode 2 no integers with -1. All for d nonsquare, d>=2.
- Completeness: for every nonsquare d and every mode there is exactly one accepted input when the claim is true; none for mode 1 when L is even, none for mode 2 when L is odd.
- (1,0) is never accepted, though it solves the +1 equation; negative numbers cannot be written.
- Least period = first q=1; both directions need a proof (q_k=1 implies a_k=2a0 and the state returns). Parity gives (-1)^L; the convergents before the end have norm (-1)^k q_k, never +-1; every solution is a convergent.
  For the last step: |N|=1 < sqrt d holds for d>=2. The classical citation must carry this for d=2 and d=3, which are small edge cases.
- Every loop ends within the evidence length, so the answer always comes under a large enough grant, also on malformed values of the right sort.
- Wrong shapes and wrong kinds: refused by admission, or a non-certificate answer; never a certificate.

## Page claims to test
d=61 pair; the five values for 13; (842401, 233640) refused; W=23237, C=1968, 3219 events for d=13 mode 0; largest x for d<=200 is at 181; 59 square-free rows below 100 (count of square-free d, 2..99: test); how the period and digit bounds are derived; what "smallest" means; whether PROOFS proves or cites the theorem; is theorem 2.1 of the cited paper that theorem.

## My guess where it could break
1. Interior q=1 not refused (two periods). 2. Truncated subtraction in m' or d-m'^2. 3. Empty period. 4. L=1 (d=2,5,10).
5. Mode 2 sentinel or mode >=3 not refused. 6. A bound stated wider than the proof (page: "exact price"; the bound for the period in terms of d).
7. Refusal on numbers with different lengths, or not in normal form (if numbers are digit lists).
8. "refuses the supplied claim": false evidence for a true solution also gives truth.0, so truth.0 does not say the solution is wrong.
Written 2026-12-23T09:43:43Z
