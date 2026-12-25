# Independent proof review — PASS WITH NITS

Scope: read only reader-packet/PROOFS.md; hand algebra, no solver, census or mathematical code. I checked conditional use of the cited theorems as stated in the packet, not the source texts themselves. This is a proof review, not an independent literature/novelty verification.

## Core and deletion separator

The four-root induced core is a 4-path plus respectively uw or vz. In H, the only nonedges (independent pairs) are uv,zv; in J, uv,uw. There are no independent triples. Each root-conditioned pair includes *all* nonroot vertices of its own attachment, which are disjoint from every other attachment. Root deletion is represented correctly by B'=0 and unchanged A, so the same formula remains valid. At x=0 the A's equal 1, enabling ratios as formal rational functions; the intact B's are nonzero because singleton root exists.

Write T's ordinary pair as (a,b), U's as (c,d), and a deleted T pair as (a',b'). The two noncommon-pair sums (including both independent pairs) for a T deletion in H are both cd(a'b+ab'); in J they are 2cd ab' (u deleted/modified), 2cd a'b (z deleted/modified). All shared empty/singleton terms agree under swap of the two T-copy positions. Hence H is the midpoint and the J displacement is ±cd(ab'−ba'). For U interchange H and J, with the roles of T and U reversed. Squaring gives the claimed sign and factor 2. The multiset is over actual one-vertex deletions, not isomorphism classes. Since coefficient x of the induced polynomial is subset size and all graphs have equal order, KSF's full histogram yields M. This implication needs only the cited necessary direction, not the converse. No assumptions about distinguished labeling beyond using a fixed rooted isomorphism between each pair of copies are needed.

## Recurrence, eight types, minimal controls

For a child X_i, deleting internal a changes the parent B ratio by A'_i/A_i and the A ratio by (A'_i+B'_i)/(A_i+B_i); subtracting indeed gives −p_iδ_i. Deleting root gives −1. For x=1 I independently obtain:

|type|A,B|R calculation|
|---|---|---|
|P2|2,1|1+1/4=5/4|
|P3|3,2|1+5/36=41/36|
|P4|5,3|1+41/225=266/225|
|S4|5,4|1+(1/25)(3/2)=53/50|
|P5|8,5|1+266/1600=933/800|
|S5|9,8|1+(1/81)(7/4)=331/324|
|Fork long|9,5|1+(16/81)(53/50)=2449/2025|
|Fork short|8,6|1+(1/16)(25/18)=313/288|

The fork short child is center with children leaf and P2, so A=2·3=6, B=1·2=2, p=1/4, R=1+1/4+5/36. Fork long child is S4 leaf-rooted as claimed. These four order-4 rooted subtrees exhaust root-child partitions (3; 2+1; 1+1+1, with two rootings for child order3). Their order in the packet is correct; all 28 unequal unordered pairs separate, not merely all 14-vertex pairs. Equality T=U gives the core reversal (u,v)(z,w), not merely an abstract equality of polynomials.

Smallest unequal degree-one controls: P2 versus P3, giving ten total vertices. At x=1 D_T prefactor has ratio 2·6=12, so M(H)−M(J)=2·144·(41/36−5/4)=−32. Root stage explicitly works for P2: ab'−ba' is −2 (root) and +1 (other endpoint), squares total5. P3 similarly has root −6, adjacent vertex +2, far vertex −1, sum squares41. The packet's 14-vertex P3/P4 values give 2·90²·(266/225−41/36)=702; P3/S4 values give 2·120²·(53/50−41/36)=−2272. Direct P4 numerator values −15,6,−2,1 and S4 values −20,4,−2,−2 yield the stated sums.

## Stem/path proof

At a node of outdegree d, child p=x+O(x²) gives p=x−(d+1)x²+O(x³); R=1+d x²+O(x³). For unary predecessor the difference map is exactly f(p)−f(q)=−x(p−q)/[(1+x(1−p))(1+x(1−q))], so order increases by one. The leading new R difference is (p²−q²)R_Z because other term p²(R_Y−R_Z) has at least one higher order under the stated invariant. Since p+q=2x+O(x²), no cancellation over Q; R_Z(0)=1. For different unary-stem lengths, compare at shallower terminal depth: one degree is 1, the other is not. For equal lengths but distinct terminal degrees compare at the shared terminal depth; propagate through common unary ancestors. Thus all unequal endpoint-rooted path orders are covered, including leaf vs path if outside degree-one restriction. No result for equal signatures. Nit: two distinct signatures have a first **outdegree** difference, rather than necessarily differing terminal outdegrees (e.g. P3 vs P4 both terminate at 0). The proof uses outdegree difference and is valid.

## All-induced second moment

Absent/present root doubles α (same unchosen product); β,γ only present and are respectively x times product (α+β), x² times product α. All subsets included including empty. Independent choices of actual subsets in the four disjoint attachments imply factorization even if two isomorphic copies have identical selected polynomial. The simultaneous T and U swaps preserve C0 and swap E,D, so sums of E²−D² and 2C0(E−D) vanish. CE factorizes as β_T·β_T·α_U·γ_U and CD as γ_T·α_T·β_U·β_U. Thus the sign and factor match L. α,γ nonzero rational polynomials (even singleton/root contributes to γ), so ratio equality follows. At x=1 both are positive. No claim of sufficiency.

Leaf triple (2,1,1) is a direct two-subset check; P2 triple (10,3,2) follows directly from four subsets. P3 (36,13,10), P4 (144,49,36) correct. Center-rooted 3-star has (50,9,4) by recurrence, so S4 (144,59,50) correct. P4 difference =2(876096−864360)=23472; S4 difference =2(1216800−1253160)=−72720. For the smallest unequal degree-one case P2/P3, L difference =2(9·36·10−10·2·169)=−280. Good independent small check because M and L both separate it without any census.

## Hypothesis and publication caveats

The proof needs finite simple trees, disjoint copies, a root-preserving isomorphism per pair, and exactly the path-plus-edge core. It works for rooted trees with arbitrary degrees internally; the recurrence and stem theorem permit root degree zero as an extension, whereas comparison against claw criteria is specifically for equal root degree one. The full ordinary-CSF equality and KSF histogram characterization are external premises as stated in the packet; no source was fetched by this reader, so cite only as separately verified by author. A zero claw difference is not KSF equality. Neither moment test proves equality if it gives zero, nor has an all-family collision or novelty result been demonstrated. PASS WITH NITS on wording and conditional citation standing, not on novelty.

## Supplement review — PASS (separate packet)

Read only reader-packet/SUPPLEMENT.md for this follow-up. Every claim below is hand-checked; no census, mathematical code, or source fetch.

For nonempty S the component formula m=s−c+k holds for cycle rank k, with k∈{0,1} in these unicyclic graphs. Thus m=s iff c=k=1. The empty subset is correctly excluded (it would otherwise contribute a constant). Independence polynomial coefficients x and x² count vertices and nonedges, respectively, so the histogram fixes this generating function. A connected unicyclic induced subset contains the entire sole triangle. In H this is u,z,w and v attaches to w; in J it is z,w,v and u attaches to z. Each selected tree part must be rooted and connected since its unique attachment exit is its root; an omitted pendant part contributes 1. This gives C_T² C_U(1+C_U) and C_U² C_T(1+C_T), difference C_T C_U(C_T−C_U). The recursion C_X=y∏(1+C_i) counts each subset exactly once. For nonempty tree X degree C_X=|X|, since its full vertex set is connected and selected, with leading coefficient 1. So unequal sizes are sufficient, not necessary. Identical C says nothing about KSF equality.

The size-8 collision construction is correct: F_P3=(1+y)(1+y²), F_D=1+y(1+y(1+y)^2)=(1+y)(1+y²+y³). F_B=1+y(1+y)(1+y+y²+y³)=(1+y+y²)(1+y²+y³). These factorisations show exactly F_L F_B=F_P2 F_D and therefore C_V=C_W. Each V,W has order 7, degree 2 at root, and unequal child order multisets; adding a unary root preserves nonisomorphism and equal C, and produces signature (1,2).

At x=1 B (children L,P3) has A=2·5=10, B_chosen=1·3=3 and R=1+1/4+41/225=1289/900. V's A=2·13=26, B_chosen=10 give p=5/18; R_V=5/4+1289/16900>33/25 because 1289>1183. W's A=3·9=27, B_chosen=2·5=10 give p=10/37; R_W=1+5/36+848/4050=1+2821/8100<27/20 because 2821<2835. Adding the unary root gives R_T−1>(25/324)(33/25)=11/108 and R_U−1<(100/1369)(27/20)=135/1369, with 11·1369=15059>14580=135·108. Thus equal-C, equal-stem pair indeed separates by deletion moment. The literature standing of the local subtree polynomial and any known minimum collision size was not checked and is unnecessary for this explicit derivation. The histogram theorem remains the separately sourced external premise.
