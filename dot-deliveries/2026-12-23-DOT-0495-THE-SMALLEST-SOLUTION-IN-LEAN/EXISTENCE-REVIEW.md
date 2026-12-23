# Independent reader — existence without a period theorem

**Disposition: PASS for the stated existence argument, conditional only on the surrounding definitions and previously established minimal-solution/convergent implication.** No period theorem is needed. This is a paper proof, not a kernel verification. I reviewed only the named supplement in `MATHEMATICIAN.md`.

Take the intended premises: integer nonsquare `d > 1`, real `T = sqrt(d)`, and `a0 = floor(T)`. Irrationality of `T` follows from the integer nonsquare premise. Let `r_j = jT-floor(jT)`. For every natural `N >= 2`, the `N+1` points `r_0,...,r_N` are distinct: equality would make a nonzero integral multiple of `T` an integer. The N half-open intervals partition `[0,1)`. Pigeonhole gives `i < j` in one interval, so with `q=j-i` and `p=floor(jT)-floor(iT)` we have `1 <= q <= N`, `0 < |qT-p| < 1/N`. Also `p > qT-1/N > 0` because `q >= 1`, `T > 1` and `N >= 2`. Hence `p,q` are positive integers. For the error `e=p-qT`,

```
K = p^2-dq^2 = e(2qT+e),
0 < |K| <= |e|(2qT+|e|) < 2T+1/N^2 < 2T+1 < 2a0+3.
```

Nonzero norm uses irrationality again. The displayed strict estimates justify the supplement's looser final inequality. If integer square comparison is used to compute `floor(jT)`, for nonnegative integer j it finds the unique `f >= 0` satisfying `f^2 <= j^2d < (f+1)^2`.

Assume by contradiction the approximating pairs arising over all N form a finite set. Their positive absolute errors have a positive minimum `delta`; choosing an integer `N > 1/delta` contradicts the strict approximation bound. Thus infinitely many distinct pairs occur. Their norms lie in one finite nonzero integer set, so one fixed K occurs infinitely often. The residues `(p mod |K|, q mod |K|)` also range over a finite set, and one residue class contains infinitely many pairs (including the harmless case `|K|=1`). Distinct pairs give distinct positive real values `p+qT` by irrationality. Select two and order them so `u2 > u1 > 0`.

Their quotient `U=u2/u1` is >1 and can be written

```
U = A+B T,
A=(p2*p1-d*q2*q1)/K,
B=(q2*p1-p2*q1)/K.
```

Both numerators are integers, respectively congruent to `p1^2-d*q1^2=K` and 0 modulo `|K|`; division by either sign of K gives integers A and B. Algebraic conjugation gives norm `N(U)=K/K=1`, so `A-BT=1/U>0`. Consequently `A=(U+1/U)/2>0` and `B=(U-1/U)/(2T)>0`; in fact both are positive integers and `A^2-dB^2=1`. This provides a positive Pell solution for every such d. No need for infinite sequences of continued-fraction states, periodicity, or a norm K that is positive.

The final inference to an eventual +1 convergent invokes the surrounding basis proof; existence itself is unconditional under the premises above. If that proof says the least positive solution occurs among convergents, the nonempty set of positive solutions has a least one under either positive integral coordinate (and also under an appropriate well-order of positive pairs). Then that solution has a finite convergent index. Neither this pigeonhole argument nor that implication supplies a guarantee that an arbitrary submitted fuel k reaches the index. This review does not claim the surrounding proof has been checked or any particular implementation terminates at a supplied bound.

**First gap:** none in the existence supplement itself. The invocation of the earlier basis proof is an external premise for the final convergent inference, not a gap in Pell existence. Explicit formulae above are useful expansions of steps omitted in the concise source, not changes to it.
