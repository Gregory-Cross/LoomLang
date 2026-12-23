# The finite certificate lemma and its eight instances (INFERENCE)

Convention: all n,m,r,h nonnegative integers, C(a,b)=a!/(b!(a−b)!) for 0≤b≤a, else 0 for a≥0. (k)_j=k(k−1)…(k−j+1), (k)_0=1. Negative top binomials excluded. Work in rational numbers, polynomial coefficients in Z, no floating-point.

**Lemma.** For fixed n and ancillary parameters let V(k)=F(n+1,k) be positive on consecutive integer interval [L,U] and zero off it, F(n,k) supported within [L,U]. (Direct telescope: V(k) can instead be any nonzero single summand throughout [L,U].) Suppose for each k in [L,U], V(k+1)/V(k)=A(k)/B(k), and the desired difference T(k)/V(k)=δ(k)/D; D depends on parameters but not k, B(k)≠0 and D≠0 there. Set G(k)=P(k)V(k)/D, including V(U+1), which is defined explicitly. If the following is a polynomial identity,
 
    A(k) P(k+1) − B(k) P(k) = B(k) δ(k),                 (1)

then G(k+1)−G(k) = T(k) at each supported k, because multiply (1) by V(k)/(B(k)D). At k=U this derivation remains valid provided V(U+1)/V(U)=A(U)/B(U), not a division by zero. For closed support take G(L)=0 and G(U+1)=0; outside support T=0 and both consecutive G=0 (including k=L−1 because G(L)=0). Finite summation cancels G(L+1)…G(U), so ∑T=0. With T=F(n+1,k)−F(n,k), the normalized sum is constant. A separately proved base value 1 and induction from n0 give ∑F=1 for all n≥n0. For direct k sum, take T=V and the result is G(U+1)−G(L) instead; no recurrence in n required. A vanishing D or B invalidates division even if (1) holds: e.g. D=0 and δ=0 may make a vacuous relation, and 0/0 is not a rational certificate. Outside support don't divide by the zero term; evaluate endpoint G using its explicit zero extension or direct formula. All claims here are finite; no limits, convergence, arbitrary complex parameters, or infinite summations.

**Normalized cases:** N=n+1; V=term(N,k)/H(N), F(n,k)=term(n,k)/H(n). The table gives H and exact A,B,δ,D, P. The ratios follow by cancelling nonzero factorials in interior; at upper edge A=0 (except if ratio nonzero for direct partial telescope below) and V(next) defined zero. At k=N the older term is 0, consistent with its ratio using N−k, including powers.

| identity/term | H(n) | A | B | δ | D | discovered P |
|---|---|---|---|---|---|---|
| row C(n,k) | 2^n | N−k | k+1 | 2k−N | N | −k |
| squares C(n,k)^2 | C(2n,n) | (N−k)^2 | (k+1)^2 | N³−2(2N−1)(N−k)^2 | N³ | k²(2k−3N) |
| Vandermonde C(n,k)C(m,r−k) | C(n+m,r) | (N−k)(r−k) | (k+1)(m−r+k+1) | (N+m)k−Nr | N(N+m−r) | −k(m−r+k) |
| first moment k C(n,k) | n2^(n−1) | N−k | k | 2k−N−1 | N−1 | 1−k |
| second factorial k(k−1)C(n,k) | n(n−1)2^(n−2) | N−k | k−1 | 2k−N−2 | N−2 | 2−k |

Row, squares: n0=0, support [0,N], H positive, D=N or N³≥1, B>0; P has factor k or k² so G(0)=0. G(N+1)=0. Base F(0,0)=1.
Square normalization old/new quotient is 2(2N−1)(N−k)^2/N³ via H(N)/H(n)=2(2N−1)/N. All other rows row quotient 2(N−k)/N, Vandermonde (N−k)(N+m)/[N(N+m−r)], moments 2(N−k)/(N−j). Thus the specified δ = D·(1−old/new) is derived, not fitted data.

Vandermonde: n0=max(0,r−m), support [max(0,r−m),min(N,r)] nonempty. Here N≥1, N+m−r≥1, k≥0 and m−r+k≥0, so D,B>0. P(k) contains k or m−r+k zero at lower edge; V(U+1)=0 as binomial out of range. Base support singleton k=0 when r≤m, else k=r−m; term/H=1 there. n<n0 both unnormalized sides zero (no valid k and r>n+m); normalization forbidden then. Full range of natural n,m,r covered. Independent hand proof in INDEPENDENT-HAND.md uses N=n+m+1, equivalent notation.

Moments j=1,2: n0=j, support [j,N], H positive, D=N−j≥1, B=k+1−j≥1. P factor k−j zero at L, V(N+1)=0. At n=j only k=j contributes j!, matching H(j)=j!. If n<j, both sides zero when RHS defined by zero branch (not evaluated via a negative-exponent expression). In general ratio follows from (k)_j C(n,k) relation and H(N)/H(n)=2N/(N−j).

**Direct k telescopes:** N=n here for alternating. For all these δ=D, so T=V. No normalization by a zero result.

| identity | V(k) | A | B | D | discovered P |
|---|---|---|---|---|---|
| alternating full, partial | (−1)^k C(N,k) | −(N−k) | k+1 | N | −k |
| hockey stick | C(k,r) | k+1 | k+1−r | r+1 | k−r |

Alternating: N≥1, L=0, U=N for full or U=h (0≤h≤N) for partial. V nonzero on [0,U], B≥1,D≥1. G(0)=0; if h=N, V(N+1)=0 and sum=0. If h<N, G(h+1)=−(h+1)/N·(−1)^(h+1)C(N,h+1)=(−1)^h C(N−1,h) by factorials (also 0 when h=N). N=0 separate: the sum is 1 for every cutoff h≥0, not 0; no claim of division by N=0 or negative-top binomial. For h>N, partial sum full with trailing zeros and same zero RHS at N≥1, not a new checker family. DLMF26.3.10 equivalent for h<N.
Hockey: n≥r≥0, L=r,U=n, V positive and extends to V(n+1)>0, B=k+1−r≥1,D=r+1≥1. P(r)=0. Upper G(n+1)=(n+1−r)/(r+1) C(n+1,r)=C(n+1,r+1) by factorials. If n=r both values 1; n<r empty sum and RHS0. No lower fictitious negative k.

**Polynomial check and theorem.** In each fixed family choose a known factor Z(k) ensuring the lower endpoint (k, k², k(m−r+k), k−j, k−r) and represent P=Z·∑c_e monomial_e with total degree of core≤d, integer c_e. D fixed, supplied coefficients independently checked against named polynomial. Matrix for (1) is coefficient linear; all coefficients equal ⇒ identity for every parameter, including non-sampled n. For normalized claims one may additionally supply Q(x)=∑_{j=0}^q b_j(x)_j where x=n−n0 and assert RHS H(n)Q(x). Check Q(0)=b0=1 and each coefficient j·b_j=0 of ΔQ, because (x+1)_j−(x)_j=j(x)_{j−1}. Distinct falling factorials monic of distinct degrees, so no missed coefficient. Then Q≡1; for q=10, Q=1+λ(x)_10 is false beyond first ten values even though all n0..n0+9 agree. For direct claims endpoints give fixed RHS, Q absent. Base fields compared to exact descriptor base values derived above; the E3 checker does not itself prove the symbolic factorial ratios/base theorem for all parameters or validate arbitrary denominators.

**What yes means:** granted the named family/graph provenance, correct admitted fixed integer input representation, independently verified matrix derivation, E3 arithmetic and control rules, successful completion with natural 1 proves the fixed-form certificate identity (1), checked fixed denominator and normalized claim coefficients; the base/code fields are merely equality checks with descriptor labels. With the above mathematical nonzero, support, edge and base proofs, the corresponding identity holds for every specified natural parameter, with special zero cases handled separately. In each of the twelve graphs the coefficient matrix for (1) has full column rank (rechecked independently in R1-MATH-CHECK.json) and the supplied coefficients solve it, so the rows have exactly one solution, so the inputs that return 1 are the padded forms (p+u,q+u) of one fixed certificate. The base fields and the identity code are only compared with constants: a 1 is no evidence for the base values. A direct family has no input for its right side, and the full and the partial alternating sum give the same graph but for the code: a 1 says nothing about their right sides, which rest on the paper alone. No general rational proof checker, no completeness for unsupported numerator/denominator forms, no novel theorem. Natural 0 means this submitted certificate failed a check; structural none is wrong kind; a stop means unknown, not false identity.
