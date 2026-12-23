# Independent paper-only reader: positive-period join (0501)

Read only `delivery/PERIOD.md`, SHA-256 `cabb96794cddadff5988bd2a1e98eb418c8630ded9b9943577dc63bab66dfa0b`. No Lean source, proof, executable, shelf implementation, or proof/checker results were consulted.

**Disposition: PASS for the mathematical argument on its stated positive-period domain, with an explicit acceptance-boundary obligation.** No counterexample to the mathematical conditional was found.

## Reconstructed reasoning and hypotheses

The paper's recurrence begins with a positive nonsquare natural d, a0 satisfying a0²<d<(a0+1)², and complete quotient (0,1,a0). Each reached predecessor must have positive divisor, positive coefficient and 0≤m≤a0. For each submitted next row (M,Z,A), require M+mp=ap dp, Z>0, d=M²+dp Z, A Z≤a0+M<(A+1)Z. Natural subtraction is then exact, division exact, and A unique by the Euclidean-floor inequality. A nonempty submitted row sequence of length L must reach (a0,1,2a0) at its last row, with no earlier row divisor 1. The row checks inductively force correspondence with the actual quotient recurrence. This is stronger than merely being a cycle.

For any positive visited index with divisor 1, the predecessor divisor satisfies z≤za=M+m≤M+a0. If M<a0, d−M²>a0²−M²=(a0−M)(a0+M)≥M+a0, contradicting d−M²=z. Thus M=a0, and the coefficient is 2a0. The recurrence from this terminal quotient returns to the first positive-index quotient and repeats, with no dependence on convergent accumulators.

The paper then invokes 0495 normSign and determinant alternation. Conditional on these cited results, norm(p_i,q_i)=(-1)^(i+1) z_(i+1). A positive nonsquare start has negative norm at i=0. For even L the first +1 occurs at i=L−1; for odd L the first terminal yields −1 and the second yields +1 at i=2L−1. No other state before the chosen index can have +1 because the next divisor is not 1.

At the first terminal (u,v) is the convergent at index L−1. The stated tail equalities imply preceding convergent (r,s)=(dv−a0u,u−a0v); applying a_L=2a0 gives (a0u+dv,u+a0v). The linear multiplication map (p,q)↦(up+dvq,uq+vp) now agrees on two consecutive convergents and respects their common linear recurrence for subsequent repeated coefficients. Therefore for odd L the second terminal is (u²+dv²,2uv)=(2u²+1,2uv), as claimed. Conditional on the cited smallest theorem, this first-hit pair is no larger in either coordinate than any positive-denominator positive Pell solution.

## Adversarial search and controls

Independent Python integer arithmetic enumerated all 969 nonsquare d in [2,1000]; found exact first terminal quotient, checked each submitted row equation and floor inequality, computed convergents through the first terminal (through the second terminal for odd L), and compared the predicted index and predicted positive pair with the first independently evaluated norm +1. All 969 were consistent. Selected:

| d | L | first +1 index (zero-based) | positive pair |
|---:|---:|---:|---|
| 2 | 1 | 1 | (3,2) |
| 3 | 2 | 1 | (2,1) |
| 7 | 4 | 3 | (8,3) |
| 13 | 5 | 9 | (649,180) |
| 61 | 11 | 21 | (1766319049,226153980) |

Attempts to give a wrong period under the stated mathematical hypotheses fail at a visible row: d=2 has actual first row (1,1,2). Repeating that row twice would satisfy the same local transition equations again, but the internal first divisor 1 violates the no-internal-1 hypothesis. For d=3, stopping at row (1,2,1) would fail terminal shape, whereas skipping it and submitting the actual terminal row (1,1,2) as the first fails d=M²+dp Z (3≠1+1). For d=2, a nonminimal positive pair (17,12) satisfies its Pell equation (289−288=1) and the *correct* one-row period still establishes (3,2). The nonminimal pair cannot be the output of the paper's finish computation.

## First missing interface hypothesis

To rule out acceptance of (17,12) paired with the correct one-row d=2 certificate, the real positive-mode acceptance interface must assert both: (i) accepted inputs satisfy the valid-start, initialized-state, nonempty row, no-internal-1 and last-row conditions above; and (ii) the accepted *submitted pair* is exactly equated to the computed finish pair, in the even and odd branches. The paper says the branch calculates the right pair, but the supplied paper alone does not establish that accepted output is bound to it. If an acceptance test merely combines a valid period with the positive norm equation for an independently submitted pair, the displayed d=2 case is an immediate counterexample to minimality. This is a conditional missing acceptance premise, **not** a claim that the actual shelf accepts the bad pair; I did not inspect that implementation. Nonempty L≥1 is also implicit in the paper's phrase “final row”; it should be explicit in an interface theorem.

No unconditional period existence claim follows merely from a supplied valid period witness. The paper explicitly confines the claim to pell.0 positive mode. Nothing in this review establishes completeness of negative witnesses or soundness of no-negative claims in pell.1 or pell.2. The latter would need separate correspondence/exclusion evidence even though parity of an actual period is relevant.
