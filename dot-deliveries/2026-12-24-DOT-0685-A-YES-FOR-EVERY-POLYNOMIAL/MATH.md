# Mathematical bridge audit (0685)

## Remove constructive Hensel lifting from soundness, not the actual divisibility work

INFERENCE: Suppose monic integer f factors q r, with q the smaller positive degree. The checker's supplied factors h_i are monic residues modulo p^a and reduce to distinct irreducibles mod the prime p. Reducing q and r modulo p preserves their leading monic terms. Unique factorization over F_p forces a partition of the given factors, with Q the lifted product of selected and R the complement. Their degrees match q,r; q≡Q, r≡R modulo p. The source verifier already tests f≡Q R modulo p^a (via whole factor product and group/complement algebra). No assertion that an arbitrary modular product *has* an integer lift is needed.

Induction on j≥1: assume q=Q+p^j U and r=R+p^j V coefficientwise over Z. Because high-degree tails agree, U,V have strictly lower degree than Q,R. Expand qr−QR=p^j(QV+UR)+p^(2j)UV. Product congruence mod p^(j+1) implies p divides every coefficient of QV+UR (divide out p^j in integers and remove divisible p^j UV). In F_p, coprimality forces Q|U and R|V; smaller-degree U,V vanish modulo p. Hence both factor differences divisible by p^(j+1). Repeat to a. This uses only uniqueness/discrepancy, not the Hensel construction/existence theorem.

CHECKED: Lift-assist/Lift685.lean gives the precise coefficient-function convolution expansion, scaling, tail-zero, exact divisibility cancellation, and full exponent induction as Poly685.uniqueness. It takes an explicit bounded-degree Cancellation p A B ka kb proposition. This proposition is not assumed as an axiom: a future proof from prime-field polynomial Euclidean/Bezout theory and irreducible distinct factorization must inhabit it. Field factorization/group selection itself is still a mathematical premise in the core-Lean join.

## Soundness needs only forward evaluation

INFERENCE: Once q is identified in a centered subgroup and its coefficients fit H, q(B) is computed by the checker. Since f=q r, evaluating gives f(B)=q(B)r(B), so q(B) divides f(B). The positive candidate is within digit bound; the actual check rejects a zero remainder. This is all that is needed for yes soundness. No proof of converse value divisibility, one-point injectivity or nonzero polynomial remainder bound required. Those facts remain necessary to establish that the same kind of certificate accepts every irreducible f (completeness) at the actual B.

CHECKED: the new current-card source and mathematical bridge prove that a bounded packed centered candidate is evaluated as the corresponding signed coefficient recurrence, and actual group value 1 is incompatible with divisibility. The new actual subset source recursion proof then shows that any selected smaller-degree group is tested. These are real program.value statements tied to exact source call indices, not just sample proof.

## An elementary coefficient bound without complex numbers

The current implemented H=(A+2)^floor(n/2) uses the classical Cauchy complex-root bound and Vieta. The proof below establishes a *different* larger bound and cannot silently validate that H.

CHECKED (Height685 and HeightJoin685, final clean kernel): For an integer factor g of degree d of monic f of degree n, evaluate at d+1 consecutive points a,...,a+d, a=2A+1, where A bounds the lower coefficients of f and n≥d. These values of f are nonzero; geometric domination by the leading monomial gives |f(t)|≤V=2(a+n)^n. If f(t)=g(t)h(t) at each integer t, then |g(t)|≤V since h(t) is a nonzero integer. Synthetic division at a writes g(t)=(t−a)g₁(t)+g(a); at the next d integer points |g₁(t)|≤2V. Reconstruct coefficients from g₁, whose degree is d−1, and the remainder g(a). Induct using the explicit natural-degree recurrence

  height(a,V,0)=V,
  height(a,V,d+1)=(a+1)·height(a+1,2V,d)+V.

The helper's Height685 proves the bounded evaluation to coefficient result and conditional factor result using the bound 0680 synthetic division theorem. Current leader completed the exact Point682 geometric bound join (HeightJoin685.coarse_factor_height, final kernel PASS). This theorem states a pointwise factor-product identity as hypothesis on ordinary integer evaluation; connecting an arbitrary formal coefficient-product relation to that evaluation is a separate pure polynomial algebra step. No complex numbers or unproved coefficient estimate installed as an axiom.

### Cost of the proven alternative

For examples in the preceding frozen panel, using this larger height at d=floor(n/2) and the same primes:

| n,A | existing H | elementary H | prime p | old sufficient M | new first p^a>2H |
|---|---:|---:|---:|---:|---:|
|4,10|144|1,616,406,250|5|625=5^4|6,103,515,625=5^14|
|5,2|16|36,200,000|3|81=3^4|129,140,163=3^17|
|6,3|125|58,549,193,170|5|625=5^4|152,587,890,625=5^16|

These are exact arithmetic comparisons, no new source execution or performance measure. Modulus and packed coefficient widths grow substantially (quartic M 10 bits to 33 bits; with T=(n+1)M²+1, packed degree-two factors need wider natural fields). The number of positional subgroup choices is unchanged for the same mod-p factorization. The proof and new source H would need a design decision, actual verifier change and replay with new valid documents. No silent replacement.

## Remaining classical/source work

- Exact H in current unchanged program: prove the complex-root/Vieta bound or approve the larger checked alternative with actual source update.
- Polynomial field theory over a verified prime: unique factorization into monic irreducibles, grouping of reductions, coprimality and low-degree cancellation (the explicit Lift685 premise).
- Full packed source product/modular division correspondence: new packing arithmetic, candidate enumeration, and carry-free multiplication facts establish significant components; complete coefficient semantics and validation structure must be joined to field group theorem.
- True factor's evaluation identity/divisibility: the paper identity is elementary; the actual source grouping endpoint is kernel checked and the exact missing mathematical appearance theorem is named as a proposition in Missing685.lean, not added as axiom.

The ordered reader statement list was frozen before proof work and stays unchanged. The reader's precise concerns are recorded separately.
