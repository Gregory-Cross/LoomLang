# Corrected independent statement review

Read only the definitions and theorem statements of final `delivery/Pell.lean`, SHA-256 `2b25fb29b9cf40e9495a5ca677a0e9d16198c274cd147540664e49d3b82c1e17`. No proof-body review, compilation, or assessment of its proof evidence in this seat.

**Previous RETURN finding resolved at statement level.** The invariant and separate tailInv now use the complete quotient of the next state. If v=next d a0 u, their two signed equations are

    v.m*u.p - d*u.q = -v.z*u.r
    u.p - v.m*u.q = v.z*u.s.

In the prior d=2, a0=1, n=0 counterexample, u=(0,1,1,1,1,1,0) and (v.m,v.z)=(1,1); the revised equations give 1−2=−1 and 1−1=0, so both hold. The previous false statement is replaced, not retained alongside a new statement.

The main smallest theorem is unchanged: given a positive nonsquare d, correct floor a0, a first-hit index n, and any natural positive-denominator solution (X,Y) of X²=dY²+1, the first-hit state has both p≤X and q≤Y. solutionIndex states every such solution occurs in the recurrence; hitOfSolution explicitly concludes a hit exists *if supplied any positive solution*. advanceGuards supplies nonnegative subtraction, strict m²<d, exact division, and positive divisor at the visited transitions. No theorem statement asserting unconditional existence of a hit for every positive nonsquare d was located, so no unconditional termination claim follows from this stated contract alone.

Independent Python integer recurrence, rerun from initial states: all 30 states through each first hit met corrected invariant, next advance guards, determinant/norm relation, and each preceding transition met adjacent opposite norms and denominator monotonicity.

| d | first n (zero based) | p | q | visited |
|---|---:|---:|---:|---:|
| 2 | 1 | 3 | 2 | 2 |
| 3 | 1 | 2 | 1 | 2 |
| 7 | 3 | 8 | 3 | 4 |
| 61 | 21 | 1766319049 | 226153980 | 22 |

Separate brute-force lower-denominator exclusion again passed for d=2,3,7; d=61 only first-hit recurrence, not brute force all smaller integers. The finite checks support the corrected statements; they are not verification of general proofs.

**Disposition: PASS for the prior counterexample correction and conditional main statement scope.** No new statement-level defect identified in this limited recheck.
