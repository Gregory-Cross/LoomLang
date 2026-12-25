# Independent classical-mathematics reader

Scope: only cycle.md, matching.md, inertia.md in the supplied reader packet. Independently worked by hand, with primary-source web checks below. No code, solver, empirical census or external contact. All algebra here is paper evidence; no priority claim.

## Cycle racks: YES, exact formula follows from envelope theorem and dihedral normal generation

SOURCE. Lực Ta, *Graph quandles: Generalized Cayley graphs of racks and right quasigroups*, v3 31 Dec 2025, https://arxiv.org/html/2506.04437v3 , Theorem 5.1, Table 1 (rack row 13,32,41,108,113 for n=3,4,5,6,7), Proposition 5.7 (quandles only, sigma(n)+1), Appendix A. Theorem 5.1 is the equivariance bridge for markings, not the dihedral enumeration. Vojtěchovský–Yang, *Enumeration of racks and quandles up to isomorphism*, 2019, https://arxiv.org/abs/1911.04991 and https://cs.du.edu/~petr/data/papers/enumeration_of_racks_and_quandles_up_to_isomorphism.pdf Theorem 3.4, establishes the envelope correspondence for a specified permutation subgroup on a nonempty carrier, using left rather than right translation convention. No conjugacy quotient is appropriate for the requested labeled markings.

INFERENCE (proof). Write r(i)=i+1 and s(i)=-i on Z/n. Every subgroup either lies in the rotation group, hence uniquely equals <r^k> for k|n, or contains a reflection and uniquely equals <r^k,r^j s>, where k|n (including k=n), 0<=j<k. This follows by intersecting with <r>, then noting all reflections in the subgroup form one coset of that intersection. Given the subgroup H, any rack R generating H has R_{h(v)}=h R_v h^-1 for h in H: the identity holds on generators by self-distributivity and extends to inverses and products. Conversely, selecting one element of C_H(H_v) at each orbit representative v extends unambiguously to H-equivariant R; the generated group is the normal closure of those selections, since every H-conjugate occurs on the corresponding orbit. The partitions by actual image-generated subgroup are disjoint.

For rotation H, its k orbits are free and all k choices independently lie in the cyclic group of size d=n/k. The generating tuples count is the Jordan totient J_k(d) by divisor inversion, including J_k(1)=1. For dihedral H write a=r^k and t=r^j s; residue action is i↦j−i (mod k). Each singleton residue orbit has a reflection stabilizer, and paired residues have trivial stabilizer. Let f=# singleton and b=(k−f)/2. Centralizer of a^l t consists of 1 and a^l t for odd d; for even d it consists of these and their products by a^(d/2), since commuting rotations satisfy 2h=0 modulo d and commuting reflections differ from a^l t by a commuting rotation. Thus odd-d tuples count 2^f(2d)^b−d^b: any reflection normally generates H because conjugating by a and multiplying yields a², generating <a> when d odd; a tuple with no reflection cannot generate H. This works also for d=1. For even d the commutator subgroup is <a²> (commutators give a² and parity quotient is abelian). A generating tuple must span H/<a²> = F₂². Conversely a tuple spanning the quotient contains a reflection and hence its normal closure contains a², so spanning suffices. For each quotient subspace M let P_M count allowed tuples whose images all lie in M; then the exact full-span count is P_full−Σ_lines P_line+2P_zero, by counting tuples of span dimension 0,1,2. Hence all packet formulas are correct and form a finite divisor/subgroup expression without enumerating rack maps. The subspace factors can be computed from the explicit centralizers, with image parity distinguishing d≡0 vs d≡2 (mod 4).

Hand controls (rotation totals; dihedral subtotals in increasing k):
n=3: 3;1+9=10 =>13.
n=4: 6;0+6+20=26 =>32.
n=5: 5;1+35=36 =>41.
n=6: 18;0+6+18+66=90 =>108.
n=7: 7;1+105=106 =>113.
n=8: rotations 4+12+15+1=32. Dihedral k=1,d=8 gives zero (one orbit). k=2,d=4: j=0 has 2 singleton orbits, reflection images in distinct lines (exponents 0 and 1), each image has multiplicity 2, so 4 full-span choices; j=1 one free orbit insufficient. k=4,d=2: two even j with three orbits, all centralizers equal V4 (H abelian), giving 2*(4³−3*2³+2)=84; two odd j with two orbits give 2*(16−12+2)=12. k=8,d=1: four even j give 4*(2⁵−1)=124; four odd j give 4*(2⁴−1)=60. Total 32+0+4+96+184=316.

SOURCE CHECK: search terms “Ta graph quandles cycle rack markings Table 1 Proposition 5.7”, “graph quandles cycle rack markings formula dihedral subgroup Ta 316”, and envelope theorem title. Found an ancillary indexed site claiming bounded continuation 316,340,748 for n=8,9,10 (https://lean.up.railway.app/); I did not rely on that claim or verify its provenance. No primary exact full cycle rack divisor expression found in these searches. Therefore classify this as a straightforward mathematical specialization of a known theorem, now proved on paper rather than a presently open empirical census. The fact that a full expression was not located is not evidence of novelty. No direct enumeration or formal kernel check RUN.

## Four-edge equal-even-clique maximal matching: NO for all even a≥2, not merely a≤32

SOURCE. Matt Burnham and Aysel Erey, *On the roots of maximal matching polynomials*, Discrete Mathematics 348 (Sep 2025) 114547, https://doi.org/10.1016/j.disc.2025.114547 (publisher abstract opened at https://www.sciencedirect.com/science/article/abs/pii/S0012365X25001554). Path/cycle real roots, non-real roots in general: nonreal roots alone do not disprove log-concavity. Peter Graham, *Counts of maximal matchings in a graph need not be log-concave*, 1 Nov 2026, https://hexagonmath.org/pdf/2611.00863v1, pp.1–2 Theorem 1 and Lemma 2: claimed counterexample t=6,a=32; uncovered-set identity is valid by direct bijection. The author's disclosure states this work has not been reviewed by experts and that AI produced proofs/code/text. I did not rerun the t=6 example. General log-concavity is thus claimed false in that current preprint; the smaller family is distinct. Search “maximal matching log concavity four disjoint edges two cliques Graham 2026” and “Burnham Erey roots maximal matching polynomials Graham maximal matchings log concave join four K2” yielded no exact result for t=4. This does not establish novelty.

INFERENCE (proof). For even a>=2, put P0=((a−1)!!)^2. Let F_m be the number of perfect matchings on 2m independent vertices joined to two disjoint K_a, divided by P0. All 2m independent vertices must pair into the cliques, with 2y going to the first clique (even by parity) and 2(m−y) to the other. Pairing these to labeled clique vertices and matching the residual clique gives
F_m=Σ_{y=0}^m binom(2m,2y) D_y D_{m−y},
where D_j=a(a−2)…(a−2j+2) for 0<=j<=a/2, D_0=1, and D_j=0 for j>a/2. Indeed (a) falling_(2j) * (a−2j−1)!!/(a−1)!!=D_j, with empty residual permitted. Thus
F0=1; F1=2a; F2=8a²−4a; F3=32a³−72a²+16a.
The expressions hold even at a=2 because the zero factors treat impossible allocations correctly. For m>=1, D_j<=a^j implies F_m<=2^(2m−1)a^m by the sum of even binomial coefficients.

Any maximal matching is identified uniquely by its independent uncovered set and a perfect matching on the complement. In G=(4K2)∨(K_a ⊔ K_a), only uncovered sizes 0,2,4 occur, as total order is even. Write m_top,m_middle,m_bottom corresponding to those sizes. In each perfect matching choose which intact K2s are used internally; all other edge-side vertices pair across the join. Define
T=F4+4F3+6F2+4F1+1,
S=F3+2F2+F1.
Then m_top=P0 T. For uncovered size 2, the edge-side choice has binom(4,2)2²=24 possibilities, each leaving two intact K2s and two singles; hence m_middle>=24 P0 S (clique-side choices only increase it). For uncovered size 4, all are in the edge side and there are 16 choices leaving four singles; m_bottom=16P0 F2.

It suffices that 36 S² > F2 T. For even a>=4,
S>=F3>= (32−72/4)a³=14a³,
F2<=8a²,
T<=128a⁴+128a³+48a²+8a+1<=206a⁴ for a>=2.
Thus 36S²>=7056a⁶>1648a⁶>=F2 T.
For a=2 exactly F1=4,F2=24,F3=F4=0, S=52 and T=161: 36*52²=97344>3864=24*161. Hence m_middle²>m_top*m_bottom for ALL equal even clique orders a>=2. There are no other interior tests with two nonzero neighboring coefficients. The family is strictly log-concave across the 3 occupied positions, including a beyond 32. No empirical run needed. This does not cover unequal cliques, odd clique orders or t>=5, or refute Graham's t=6 claim.

## W5 single-vertex inertia extension: NO on entire 2^15 neighborhood domain

SOURCE. Hongzhang Chen and Jianxi Li, *Counterexamples to a conjecture on graph inertia*, v1 8 May 2026 (HTML also displays Aug 24, 2026; use arXiv version date), https://arxiv.org/html/2605.07196v1, §2 Proposition 2.1, §3 and §1. This establishes W_k inertia (binom(k,2)+1,0,k−1) for k>=5; W5 is nonsingular with inertia (11,0,4). It also supplies the graph and incidence-block decomposition. It is a counterexample to a proposed bound, not a proof of optimality. Search “Chen Li Counterexamples conjecture graph inertia W5 2605.07196 4 negative eigenvalues” and “W_5 inertia extension Chen Li 12 positive” found no primary result deciding the single-extension sign problem. No priority claim.

INFERENCE (paper proof). Let B be the 5×10 ordinary incidence matrix of pairs of [5]. Write J with appropriate dimensions and 1 for all-ones vectors. Then BB^T=3I+J, B1=4*1 and B^T1=2*1. The W5 adjacency is
A = [[J−I,B],[B^T,I+J−B^TB]];
in the lower-right block disjoint pairs have entry 1, intersecting distinct pairs 0 and diagonals 1+1−2=0. For neighborhood v=(u,z) binary, with u indexed by [5], z by the ten pair vertices, set alpha=sum u, beta=sum z, and e=u^TBz. Solve A(x,y)=(u,z). A direct solution is
x=Bz+2u−(alpha+2beta)1/4,
y=z+B^Tu−alpha1/2.
Verification: X=sum x=(3alpha−2beta)/4, Y=sum y=beta−alpha. The top block X1−x+By=u by BB^T=3I+J. For the bottom block, By=u+x−X1, so B^Tx+y+Y1−B^TBy=y+(Y+2X)1−B^Tu=z since Y+2X=alpha/2. Thus solution exact; since A nonsingular it is the unique inverse action.

Taking v^T A^-1 v and noting u^T u=alpha and z^T z=beta gives
q=alpha(8−alpha)/4 + (1−alpha)beta + 2e.
For fixed U={i:u_i=1}, the choice z_S=1 adds (1−alpha)+2|S∩U| to q's baseline. Minimize individually by including negative terms and excluding positive terms, choosing zeros arbitrarily. For alpha in 0,1,2,3,4,5 respectively the minima are:
0 (all weights +1);
7/4 (weights 0,2);
0 (baseline 3, three disjoint pairs of weight −1);
7/4 (baseline 15/4, one disjoint pair of weight −2, crossing weights 0);
0 (baseline 4, four crossing pairs of weight −1, no disjoint pair);
15/4 (every pair weight 0).
Every possible neighborhood therefore has q>=0. Congruence by block elimination turns the extended adjacency into diag(A,−q), so it has inertia (11,1,4) if q=0, or (11,0,5) if q>0; never (12,0,4). Isolated and duplicated-column controls yield q=0, pendant at a_i gives q=7/4 and pendant at a pair vertex q=1. This is a complete analytic exclusion, even of non-reduced extensions. It cannot speak about another 16-vertex graph not containing induced W5, or adding two or more vertices at once.

## Disposition
All three packet questions have mathematical paper resolutions; their exact published priority is unestablished. The cycle expression is a direct specialization of already published theory and can be kept as formula-verification work. Both proposed searches are analytically excluded on their entire stated domains, with stronger scope for the matching family. The inertia exclusion uses a short rational quadratic certificate and exposes an exact obstruction. Any implementation/Lean validation is separate; NOT RUN here.
