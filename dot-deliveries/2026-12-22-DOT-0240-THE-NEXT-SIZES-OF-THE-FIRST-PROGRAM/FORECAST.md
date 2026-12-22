# Phase accounting and the next size — scoped to this particular H example

**SOURCE**: 0178 build_ht.py 38–77 (enumeration), 79–117 (walks), 119–150 (rank and top controls), RANK-ALTERNATIVES.md 17–19 and the H8 document. The given eight-cell constructor changes only xorrows; do not extrapolate its costs to another elimination algorithm. **INFERENCE**: phase_counts.py separately tallies the fixed completed matrices and evaluates the formulas below. All six phase cross-checks agree, with exact counts in PHASE-CHECKS.json. No H10 program or table was generated or executed.

## Pairing and clock

Let k=t/2, N=(t−1)!!, E_j=product_{i=0}^{j−1}(t−2i−1) for j=0..k, S=sum E_j, P=S−N and R=sum_{j<k} E_j (t−2j)(t−2j−1)/2. Each choice of first remaining vertex's mate gives exactly one new state. Number of children is S−1, nonleaf states P, and restore invocations in enumeration R, because restoring q passed candidates has q+1 visits.

These count **paid steps**, exclusive of incoming top-level phase call:
- pairings: 13t+15; enumerate: 23N+28P+2.
- children: 29(S−1)+2P; restore: 11(R−S+1)+2(S−1).
- Packed encode own work: 52N paid; flag: 40N paid; mate: N[29k+19(k(k−1)+(8−t)k)+2(8−t)] paid. For each real matched edge, first endpoint succeeds in 12 events and second in 17; each skipped edge in a mate lookup costs 19; each padded query visits all k then the 2-event empty case. All these terms are direct counts of reached children and priced forms, not elapsed work.
- General edge-list encode is 2N instead of the three packed terms: one fast-selector local and one edges local.
- Clock setup: 10k−6 paid events (k−1 recursive visits, one exit).

These reproduce pairing paid steps 1,521 / 8,595 / 62,724 and clock 14 / 24 / 34 at t4/6/8. At t10 N=945; E=(1,9,63,315,945,945), S=2,278, R=4,077, unexecuted fallback pairing forecast 154,149 paid, clock 44. Exact W/C at t10 not derived (width/branch dependent). Top incoming calls stay outside phases in the meter.

## Compatibility matrix

For a fixed matching A, choose r−1 of its other k−1 edges to share the alternating component of the first edge containing vertex 0. On these r edges there are 2^(r−1)(r−1)! possible connected second matchings: fix one edge orientation as starting direction, order the r−1 remaining edges, choose their orientations. Pairings on remaining 2(k−r) vertices contribute (2(k−r)−1)!!, taking (−1)!!=1. Thus across both axes the paired-hop count H is

    H=N sum_{r=1}^k r binom(k−1,r−1) 2^(r−1)(r−1)! (2(k−r)−1)!!.

The clock body pays seven at its last paired hop and thirteen at a continuing hop. The fixed matrix/row setup excluding walk body is 28N²+33N+2 paid. Therefore packed phase paid=22N²+13H+33N+2. Construction=5N²+8N (five per bit-list cons, five outer cons per row, three for a row's nil). Let B=N²+(2H−N²)sum_{v=1}^{t−1} bits(v)/(t−1). This is the sum of widths of all visited index vertices: every paired hop visits exactly its two distinct vertices until closing, vertex 0 appears in every pair, and the other labels are symmetric when all ordered pairings are included. Two get operations add 2+their index widths above three local+two get paid counts; the remaining matrix structure adds 12N²+14N above paid counts. Hence packed W=paid+2H+B+12N²+14N. Reproduces all three matrix steps/W/C exactly; H=15, 525, 33,075.

t10 cannot use that packed body. The stipulated fallback visits edge lists, increases numeric counter, tests exact final length. The paired-hop count still holds mathematically (3,274,425), not packed tariffs. Its fixed nonwalk steps are 27N²+30N+2; scanwalk body contributes 19H−4N² exclusive of mate calls. Two valid nonempty mate queries per hop each cost at least 12 and at most 19(k−1)+17. Thus a conservative fallback matrix interval of **161,368,202..691,825,052 paid**. This bounds only the assumed completed source path, not installed data or process time. Exact W/C and branch-specific scan depth not forecast.

## Rank phase (unchanged reduction path, two fixed bodies)

Let A=sum over original N columns of the present row count, r=final rank, X=number of existing-pivot row XORs, L=sum of their tail lengths, b=sum of ones in their first tail operands. The fixed ordered row reduction counts 21 paid steps for zero-head, 22 for first pivot, 29 for subsequent nonzero head inclusive of incoming XOR call. A restart costs 11 and final empty row check 5. All fixed tests reached on these tables; if all rows disappeared early the formula would need a new terminal case. Hence eliminate-only 21A+r+8X+11N+5. No new rank method was introduced. For each XOR of length ell with a ones in first tail:
- fold body including restore: 32ell+a+7 paid; eight body: 125g+a+(3 if q=0 else 15q+1), (g,q)=divmod(ell,8). Count eight's 44 subject/get reads, 48 conditional bit events, 23 cons events and 10 recursion prep/call per full chunk; each first-one adds an event, residual q includes explicit nil.
- Both: common C=5A−3r+6X+6N+sum_{i=1}^r bits(i). Fold adds 10L (temporary reverse, then final list), eight adds 5L. Terminals' nils counted in common C.

These explain paid and C exactly on the six completed paths. For t10, pivot path A,X,L,b not known without enumerating it. Conditional on r=16, N(N−r)≤A≤N²; first column has 2^(k−1)(k−1)!=384 ones, so at least 383 equal-length 944 XORs. A full eight-depth traversal of that first nontrivial row therefore calls for **121 frames**, over the card's 64-frame ceiling. Eight cannot finish under that bound; first obstruction is a prediction, not a run. Fold still has the source-level fixed-depth proof (conditional on tail reuses). Its broad paid bracket if rank=16 is 30,021,830..13,941,917,645 (first-column lower, at most N XORs per column and maximal widths upper). This is a valid broad conditional range, not an estimate of actual cost. The rank=16 belief is an extrapolated known-family expectation, not certified in this card.

A planning **scenario** (not confidence interval): scale the measured fold rank paid at t6 and t8 by (945/N)^3, yielding 3.82 billion and 1.04 billion respectively. Adding fallback matrix interval gives an illustrative total 1.20–4.51 billion paid steps. Neither bound says which phase actually dominates at t10. Rank dominates the t8 measured fold and eight runs; the matrix fallback is newly expensive. A one-hour scenario then needs ~333,000–1,253,000 paid events/s. No native/timing calibration exists; the tiny Python model has no actual E3 record work and cannot establish this throughput. The only stipulated eight-body saving is real at fixed t8, not a solution to width-growing costs.

At t8 ~105k logical cells peak; scaling by the N² ratio 81 suggests ~8.5m cells if the same density held, but fallback changes layout, rank trajectory and activation history. Physical 1 GiB would permit only ~126 bytes per scenario cell before any additional storage; actual per-cell allocation, tickets, durable keys, record buffers, stack and interpreter costs unknown. No 1 GiB/one-hour fit verdict. Streaming records might address retention but byte counts are surrogate/history, not a measured compiler cost.
