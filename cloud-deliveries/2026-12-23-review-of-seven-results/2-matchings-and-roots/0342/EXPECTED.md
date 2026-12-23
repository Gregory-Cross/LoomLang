# 0342: what I expect (written before the author's proof, freeze, report, tests and logs)

Read so far: the constructors `sturm.py`, `integer_base.py`, `fraction_base.py`, the edition page E3 and `READER.md` (four hand rows with their answers). Nothing else of the author.

## Input and claim
Input (p, x, y, s, k). An integer is `zrow.0(n)` = n or `zrow.1(n)` = -n-1, so there is one zero. A polynomial is a nested list, lowest coefficient first, last coefficient not 0; the zero polynomial is the empty list. An endpoint is (mode, u, v), mode 0: u/v with v > 0; 1: minus infinity; 2: plus infinity. s is a list of rows (a, b, q, r), k a natural. The answer `sturm.0(k)` should establish: p is not zero and has exactly k distinct real roots in (x, y] (finite x < y), or on the whole line.

## My proof
Put S0 = p, S1 = p' (computed by the program, not supplied), row i gives a_i S(i-1) = q_i S(i) - b_i S(i+1), a_i, b_i > 0, deg S(i+1) < deg S(i), and the walk stops exactly at the first remainder 0. So S(t) = last nonzero element.
1. Every S(i) with i < t and S(t): going up, S(t) divides all; going down, a common divisor of p, p' divides all. So S(t) = c gcd(p, p') over Q, c not 0.
2. Put T(i) = S(i)/S(t). At any real z the variations of (S(i)(z)) and (T(i)(z)) agree when S(t)(z) ≠ 0. The T obey the same identities, T(t) = 1, so two neighbours never vanish together; if T(i)(z) = 0, 0 < i < t, then a T(i-1) = -b T(i+1): opposite strict signs. So passing z the variation changes only through T0, T1.
3. If p(z) = 0 with multiplicity e, then p'/p has a simple pole with positive residue e, so p p' goes from - to +: one variation is lost. If p(z) ≠ 0, none lost. (Holds for e > 1 too, as T0, T1 have the ratio of p, p'.)
4. The program takes the sign of S(i) just to the right of an endpoint: the first nonzero derivative at the point. For points z in (x, x+eps) no S(i) vanishes, so V(x+) - V(y+) = number of distinct roots in (x, y]: a root at x is passed already, a root at y is counted. Also S(t) may vanish at the endpoint: harmless.
5. Whole line: sign at +infinity = leading sign; at minus infinity times (-1)^degree; same argument.
6. p a nonzero constant: p' = 0, chain empty, k = 0. Degree 1: S1 constant, one row (a, b, q, []), b free.
The positive multipliers may differ from row to row; they need not be normalised.

## Special cases
- Zero polynomial: must be refused (infinitely many roots). Zero coefficient at the end: refused.
- x = y and x > y: refused, though 0 is the true count for (x, x]; a completeness restriction only.
- Half-lines (x, +infinity): refused by the interval test, as I read it. The author must say so.
- Infinite endpoints still carry an integer and a positive denominator.
- Negative denominators cannot be written (a natural is asked for); zero is refused.
- Chain too short (last remainder not 0), too long, with remainder of degree not smaller, with a or b zero: must be refused.
- Negative leading coefficient of p or of S(i): no special case.
- Completeness: every nonzero p has a chain by pseudo-division, so every true claim on finite x < y and the whole line has an accepted certificate.

## Guards I will take away, and what I expect
Needed: p nonzero, a > 0, b > 0, identity, end of chain (r = 0), strict degree (else the walk is still right? if the walk ends the identities alone give the proof; the bound then protects only termination of proposers, so I expect it to be redundant for truth), interval order, denominator > 0, last equality with k, k for constants. Validity of q: probably only format. Validity of p and r: a trailing zero gives a wrong sign at infinity: needed.
V(x) >= V(y) : implied by the theorem.

## My tests and planted faults
Oracle: own exact root isolation by a separate method (rational arithmetic with squarefree part and Descartes / bisection or Vincent), not Sturm. Box: small degree and height, all intervals from a small set of endpoints, all k from 0 to degree + 1, right chains rescaled, wrong ones from a box. Planted faults: every guard taken away; evaluator with `Compare` swapped; oracle counting with multiplicity.
