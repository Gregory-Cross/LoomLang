# Mathematical proof packet — rooted-tree attachments to Orellana–Scott path

Read this proof packet (no rank included). All calculations here are paper derivations; no mathematical program ran. Check algebra, domain, and whether a known theorem already gives the exact result.

## Setup

Let T,U be nonempty rooted unlabeled trees. Use disjoint copies at vertices u,z (T) and w,v (U), identifying their roots with these four core vertices. Include edges uz,zw,wv. Let H add uw, J add vz. On removing zw the swaps u↔z and w↔v, extended by the chosen rooted isomorphisms of copies, give an automorphism that interchanges the unordered pairs {u,w} and {v,z}. Thus Orellana–Scott Theorem 4.2 (https://arxiv.org/abs/1308.6005), as restated in Pierson–Samanta Theorem 3.1 (https://arxiv.org/html/2508.17682v2), supplies equal ordinary chromatic symmetric functions. Pierson–Samanta Theorem 3.3 distinguishes the Kromatic functions when new root branch counts differ; with degree1 at both roots, its induced claw difference is zero, not equality of Kromatic functions. Later Samanta primary report, September 2026, https://yau-assets.yau-science-awards.org/upload/202611/05/841308dcaf224f23ac04271f77217bb5.pdf Theorem 4.2 and Corollary 4.3 gives exact claw difference 2(deg_root(U)−deg_root(T)) in base-path case. Still zero here.

Pierson Corollary 1.6, https://arxiv.org/html/2502.21285v2, gives equality of Kromatic symmetric functions iff multisets of entire induced-subgraph independence polynomials I_G[S](x) agree (actual subsets, not isomorphism classes). Because the x coefficient is |S|, this also gives the multiset of polynomials of one-vertex deletions, including repetitions.

## 1. Full polynomial control and general rooted deletion separator

For rooted X put A_X(x)=I_{X−root}(x) (counts root unchosen) and B_X(x)=x I_{X−N[root]}(x) (counts root chosen; x tracks independent-set size). If the root is deleted in a modified attachment set its B'=0, A'=I_{X−root}; for any other deleted vertex a, let (A',B') be the root-conditioned counts after deleting it. In algebraic expressions A(0)=1 and B(x)≠0 for an intact nonempty rooted tree. Work in Q(x).

For arbitrary attachments with pairs (A_i,B_i), define p_i=B_i/A_i and F0=1+p_u+p_z+p_w+p_v. Independent core sets in H have no 3-set and its independent pairs are {u,v},{z,v}; J has pairs {u,v},{u,w}. Hence, writing P=∏ A_i,
I_H=P(F0+p_u p_v+p_z p_v), I_J=P(F0+p_u p_v+p_u p_w).
For identical T copies and U copies, p_u=p_z=r and p_w=p_v=s, both full polynomials are A_T² A_U²(1+2r+2s+2rs). The root-absent deletion case is also covered because B'=0.

For each vertex a of rooted X, put δ_X(a)=B'_a/B_X−A'_a/A_X, and define the rational function R_X=Σ_a δ_X(a)^2. Let M(G)=Σ_{v∈V(G)} I_{G−v}(x)^2. M(G) is determined by KSF, by Corollary 1.6.

Claim:
M(H)−M(J)=2(A_T B_T A_U B_U)^2 (R_U−R_T).

Proof. For a deletion at the same vertex a in either T copy, compute I_H using the two independent core pairs. Both choices in H have common value y. The two choices in J have values y±D_T(a), where D_T=A_U B_U(A_T B'_a−B_T A'_a). To verify unnormalized algebra, write A'_T,B'_T in place of one T root pair. For J at u (where both independent pairs incident) versus H at u, the difference is the coefficient expression B_U A_U (B'_T A_T−A'_T B_T); at z the sign reverses. This is immediate by subtracting the two pair products and common term F0P. For U copies the roles reverse: in J both deletions give common value y', and in H the two choices give y'±D_U(b), D_U=A_T B_T(A_U B'_b−B_U A'_b). The sum of squares for a split pair exceeds that for doubled centre by 2D². Grouping all deletions by the corresponding vertex of the two isomorphic attachments partitions every deleted vertex exactly once; summing proves the formula using D_X=(A_T B_T A_U B_U)δ_X. Thus if R_T(x)≠R_U(x), or even their values differ at x=1, KSF(H) differs from KSF(J).

## 2. Compute R recursively; exact finite family and broader stem criterion

Let children subtree roots X_i form a rooted tree X. Then A_X=∏I_{X_i}, B_X=x∏A_{X_i}. Put p(X)=B_X/(A_X+B_X). For deleting root, δ=-1. For a vertex a in child X_i, B'_X/B_X=A'_{X_i}/A_{X_i}, A'_X/A_X=(A'_{X_i}+B'_{X_i})/(A_{X_i}+B_{X_i}) (all other factors cancel). Subtraction gives δ_X(a)=−p(X_i)δ_{X_i}(a). Therefore
R_X=1+Σ_i p(X_i)^2 R_{X_i},     p(X)=x∏(1−p(X_i))/(1+x∏(1−p(X_i))).

At x=1, leaf L has (A,B)=(1,1), p=1/2,R=1. All rooted trees with root degree1 and order 2–5 fall into the eight types below: delete root, equivalently choose a rooted tree of order1,2,3,4 (counts 1,1,2,4 by root child partitions). P_m paths rooted at endpoint, S_m stars rooted at leaf. Fork is unrooted 5-vertex tree with degree3 center and limb lengths 1,1,2; short/long specify chosen leaf.
|Type|A(1)|B(1)|R(1)|
|P2|2|1|5/4|
|P3|3|2|41/36|
|P4|5|3|266/225|
|S4|5|4|53/50|
|P5|8|5|933/800|
|S5|9|8|331/324|
|Fork long|9|5|2449/2025|
|Fork short|8|6|313/288|
Note optional check: the A,B for fork long/short should be recomputed from the subtrees; R values are from recurrence. The strict order of R(1): S5<S4<Fork short<P3<P5<P4<Fork long<P2. For instance fork long's child is S4 (leaf-rooted), p=4/9,R=53/50; fork short's child is center with a leaf and P2, A=6,B=2,p=1/4,R=1+1/4+5/36=25/18. All entries R distinct, proving separation for every unordered unequal pair among the eight (28 pairs), including equal root degree. Identical T,U make H,J isomorphic by core reversal. Original two 14-vertex examples T=P3,U=P4 or S4: direct δ numerator vectors A B'−B A' for T are −6,2,−1 (sum squares41); for P4 −15,6,−2,1 (266); for S4 −20,4,−2,−2 (424). Formula gives M(H)(1)−M(J)(1)=702 and −2272 respectively. Check no all-graph KSF claim is made.

Formal stem criterion (arbitrary orders): for a rooted subtree of d children, p=x−(d+1)x²+O(x³), R=1+d x²+O(x³), by recurrence and p(child)=x+O(x²). For a one-child root over subtree Y, if p_Y−p_Z has leading order h≥2 and R_Y−R_Z has leading order ≥h or vanishes, then the new p difference has leading order h+1 by f(p)=x(1−p)/(1+x(1−p)), and the new R difference has leading order h+1: the term (p_Y²−p_Z²)R_Z has nonzero leading coefficient because p_Y+p_Z=2x+…, while p_Y²(R_Y−R_Z) has order ≥h+2. Thus if first terminal degree on the unique-child stem differs, the R functions differ after propagating to root. More precisely the stem signature is number of consecutive degree-one child steps followed by terminal outdegree d≠1 (0 at leaf or ≥2 at branching). Two distinct signatures have a first d difference; at this depth p and R differences both have order2 with nonzero coefficients, then propagate along common stem. Covers all distinct end-rooted paths of arbitrary orders and all different stem signatures, not same-signature arbitrary trees.

## 3. Independent all-induced-subset moment criterion

For rooted X, for every subset S⊆V(X), let a_S=I_{X[S]−root}(x) if root present, or I_{X[S]}(x) if absent; b_S counts independent sets using root (zero if absent). Define α_X=Σ a_S², β_X=Σ a_S b_S, γ_X=Σ b_S². Each sum counts labeled subsets once. If children X_i, recurrence
α_X=2∏(α_i+2β_i+γ_i), β_X=x∏(α_i+β_i), γ_X=x²∏α_i.
Because whether root present or absent, its unchosen contribution is product of child full polynomials; chosen contribution only if present, x product child unchosen. This does not require reconstructing the entire rooted-state distribution.

Let L(G)=Σ_{S⊆V(G)} I_{G[S]}(x)^2. With arbitrary independent subset choices for each attachment, expand H/J products using previous core formula without dividing by a_i. Write common unnormalized base C0=P F0, common independent-pair term C=B_u A_z A_w B_v; remaining pair term E=A_u B_z A_w B_v for H, D=B_u A_z B_w A_v for J. Swap T-copy u↔z and U-copy v↔w simultaneously. It preserves C0 and maps E to D, so sums of E²−D² and 2C0(E−D) vanish across all choices. Remaining 2C(E−D) sums by independence to
L(H)−L(J)=2(β_T² α_U γ_U−α_T γ_T β_U²).
Thus KSF equality requires ρ_T=ρ_U, where ρ_X=β_X²/(α_X γ_X), as well as R_T=R_U. Both necessary conditions are valid at x=1 as well. Independently check this via expansion; no converse claimed. For T=P3 and U=P4, αβγ(T)=(36,13,10), U=(144,49,36), so proposed difference 2(169·144·36−360·2401)=23,472. For S4, αβγ=(144,59,50); difference 2(169·144·50−360·3481)=−72,720. (Arithmetic sign and magnitude to be independently checked.) This second route is distinct from full vertex-deletion R and does not perform an induced-set census.

## Remaining question
If rooted T,U have identical stem signature and both rational functions R,ρ, the two moment tests used here cannot distinguish them. They may still have different KSFs; equal scalar moments never prove histogram equality. An all-family theorem or a counterexample remains unestablished. No search was run. A smaller future proof-route test is to find first collision of joint necessary signatures among one-child rooted trees, rather than counting all induced polynomials of giant graphs. Please inspect the rational-function recursion, finite arithmetic and claim boundaries.
