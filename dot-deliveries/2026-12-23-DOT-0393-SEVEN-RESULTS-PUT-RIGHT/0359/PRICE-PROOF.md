# Price: static site bound and fixed-family scale

SOURCE · E3-b exact charges; model.py counts generated source graph sites. For a definition g, K(g)=all written sites plus recursively expanded non-loop callee blocks for every written call occurrence; recursive loop calls themselves counted at caller sites but their bodies counted by activation bounds. Overcounts unreachable alternatives, so safe. BLOCKS.json records actual read-off values:
branchLoop62, check404, countE37, countF42, countV32, edgeDarts340, edgesValid62, euler118, facePositions141, faces44, forestLinks232, forestRows77, ownerInverses160, ownerRows67, pathSteps194, paths144, rotationPositions63, rotations44.

INFERENCE · For a valid-size accepted graph, n vertices, m edges, h face cycles (h≤2m), c component roots (c≤n). Bound event count
E0=1+K(check)+(m+1)K(edgesValid).
Planar add:
(n+1)[K(forestRows)+K(forestLinks)+K(rotations)+K(euler)]
+(m+1)K(edgeDarts)+(2m+n)K(rotationPositions)
+(h+1)K(faces)+(2m+h)K(facePositions)
+c[(n+1)K(countV)+(m+1)K(countE)+(h+1)K(countF)].
Each loop iterates the indicated size plus termination. Every rotation/face position corresponds bijectively to one of 2m darts, with one termination per list. The euler block includes eulerRoot fixed work as a conservative overcount even for nonroots; actual count scans only at roots. Nonplanar add:
(n+1)[K(ownerRows)+K(ownerInverses)]
+(b+1)K(branchLoop)+(p+1)K(paths)+(n+20)K(pathSteps),
where b≤6,p≤10, sum of path edges≤n−b+p due disjoint internal ownership, plus p terminal steps gives≤n+20. All calls inside the loops are counted by K. Thus accepted E=O((n+m+1)(c+1)) planar, O(n+m+1) nonplanar; worst with many isolated components quadratic.

Let b0 be the largest input natural bit width; B=max(b0,bits(2n+2m+12))+2. All actual indices, counts, root/depth/edge IDs and intermediate adds/subs on accepted input are ≤2n+2m+12 (or already supplied natural), and tuple sizes bounded by those counts. E3-b maximum event W≤5B+4+4bits(4B+4), C≤B+1 (only small case formation, numbers from adds/subs/length; no large tuple construction). Multiplying by E_bound gives proved total W and C ceilings, checked on all18 accepted main starts. Since accepted IDs have logarithmic width, W,C=O((n+m+1)(c+1)log(n+m+2)) planar and O((n+m+1)log(n+m+2)) negative. These are logical tariff quantities, not memory or native time. Arbitrarily malformed input can contain unbounded sizes/digits independent of n,m; their refusal price must include actual supplied widths/lengths. No claim fixed n,m-only price for arbitrary bad extra data.

For each accepted planar edge, edgeValid has at least3 compares, edgeDarts root test1 and two dartMeta each8, rotationPositions two darts each3, facePositions two darts each4: at least34 compare events per edge. Any natural compare W≥23 (minimum unequal widths 1,2; equal min1,1 costs24), so W≥782m. For connected paths n−1 edges and cycles n edges, this proves all sizes with m>floor(10M/782)=12787 cannot fit; measured adjacent bracket alone does not establish all intervening n beyond its upper end are infeasible.

For n isolated vertices, countV scans n vertex rows separately for every one of n roots, each step includes two natural compares and index increment (add W≥24), so W≥70n². Thus n≥378 cannot fit ten million. We can prove the exact edgeless-family maximum by exhaustive n1..377 with the accelerated *exact* countV price recurrence below, checked against full E3 graph model at frozen sizes and the actual frontier. This is a separate analytical model, not compressed physical evaluation.

## Exact countV recurrence in edgeless graph

INFERENCE · In countV(A,n,rt,i,c) for A[v]=(v,0,0), initial i=c=0, root rt<n, there is exactly one hit i=rt (c before hit is0). For each i<n:
- loop compare i,n: 2 local reads plus tariff K(i,n);
- recursive arguments A,n,rt: 3 reads; inc(i): 2 reads plus A(i,1);
- root(A,i): two reads, get(i) W2+bits(i), literal0 and get(0) W3 =8+bits(i); compare via eq includes second local, paid call, two locals, comparison K(i,rt), one literal =5+K; thus 13+bits(i)+K total;
- unmatched branch local c=1 work; matched branch inc(c)=2+A(0,1). Tail call debit1.
Unmatched step W=22+bits(i)+K(i,n)+A(i,1)+K(i,rt), C=4+bits(i+1), E=22. The single matching branch adds W=1+A(0,1), C=1, E=2. Terminal i=n has W3+K(n,n), C2, E4. Sum i=0..n−1; K(i,rt) depends only widths, so histogram of widths computes it exactly. CountV returns1. Other functions remain ordinary exact graph model. Verify every predicted price against full model at n1..16,32,64,128 and adjacent true frontier; any discrepancy stops analytic inference. Bound Eq coverage for all other operations unchanged. No acceleration used for actual native.
