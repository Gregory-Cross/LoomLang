# A number to allow, without running the graph
Draft (hand source proof; final kernel joins not adopted). Let bits(0)=1. For a graph with n vertices, m edges, path length p, and M the largest absolute integer anywhere in the input, use D=bits(max(6,n+1,m+1,p+1,(p+3)max(1,M))) for the finite shortest-walk certificate (s,t valid, S,T,P each length n, natural path IDs). Its count vector is
(U,G,L,X,A,S,K,T)=(796,62,11,59,14,19,1,1)+n(103,5,1,10,3,0,0,0)+m(275,26,2,21,6,10,0,0)+p(61,7,0,4,3,1,0,1).
Multiply coordinatewise by the work and construction tariff bounds:
U=(1,0), G=(2D+2,0), L=(D+1,D), X=(4D+4+4b,2), A=(5D+3+4b,D), S=(5D+2+4b,D), K=(D+2,2), T=(3D+4,4), b=bits(4D+4). Sum both axes. A path of one edge cost1 with n=2 gives 9168/514.

For the planar certificate, let h=#faces, R=sum lengths of rotation lists, F=sum lengths of face lists, z=#forest rows that name their own vertex as root. Use D=bits(8max(5,n,m,h,R,F,M)+8), same eight tariff bounds and a count-vector polynomial:
constant (788,63,19,57,13,0,1,0)
+n(335,28,2,26,7,0,0,0)
+m(275,30,9,22,5,0,0,0)
+h(131,13,2,9,6,0,0,0)
+R(45,4,0,4,1,0,0,0)
+F(98,12,1,7,5,0,0,0)
+z(136,12,0,10,8,0,0,0)
+zn(23,2,0,2,2,0,0,0)
+zm(26,4,0,2,2,0,0,0)
+zh(29,6,0,2,2,0,0,0).
Need the ordinary tuple certificate: n rotations and forest rows, 2m dart rows, h face rows; graph indices natural. The triangle on the shelf gives 31476/1722.

A bound is about an ordinary unmarked logical return, successful or wrong witness; too little allowance may stop, not establish a mathematical no. The two formulas require the stated shape, not arbitrary malformed raw input. They bound the actual quote rows and source loops by a hand proof; a final universal kernel join is still pending. No host time/memory promise. These are intentionally not displayed as 'always enough, proved' in the existing command until independently qualified.

20 bounded packed colouring: see below. This study's currently targeted narrower guaranteed domain is a *correct canonical certificate*: graph rows of n bits, valid symmetric loop-free graph, k≤n, a proper list of n colours <k with k increasing joined vertices each<n. Original proposed bound was wider bounded shape including false certificates; the source-join for that wider domain remains open unless separately proved. Let A=n(n−1)/2, B=k(k−1)/2, r=max(1,n), l=bits(max(5,n)), p=bits(4l+4). Multiply counts by tariffs, sum each axis:
unit 115+105n+42k+66A+33B at (1,0)
get 5+5n+k+5A+3B at (2+l,0)
length 4 at (1+l,l)
compare 31+21n+9k+9A+5B at (4l+4+4p,2)
row compare n at (4r+4+4bits(4r+4),2)
subtract 4n+2k+2A+B at (5l+4p+2,l)
shift-right 2n+3A+B at (3r+2l+4bits(2(r+2)),r)
AND n+3A+B at (r+4+4bits(2(r+3)),1).
Example: triangle, n=k=3; r rows (6,5,3), colours(0,1,2), joined set(0,1,2).

13 plain binary code: n coordinates, m generator rows, d claimed positive distance, bit values. Require rectangular binary matrix, coefficient vector length m, witness word n, complete lower table 2^m binary words length n. Only the plain mode. Put P=2^m−1, vt=mn+m+2n; B=bits(max(6,n,m,2^m,d)), p=bits(4B+4). Six count columns U,X,A,G,L,K. Multiply each row by multiplicity and sum.
check (104,0,0,6,5,2) ×1
matrix (9,0,0,0,1,0) ×1
matrixScan (15,1,1,1,0,0) ×(m+1)
vec (8,0,0,0,1,0) ×(m+3)
vecScan (14,1,1,1,0,0) ×(vt+m+3)
wordProof (24,0,0,2,1,0) ×1
wordScan (26,1,2,1,0,0) ×(n+1)
colParity (21,1,1,3,0,0) ×n(m+1)
plain (32,0,0,2,1,1) ×1
pow2 (10,1,2,0,0,0) ×(m+1)
weight (12,1,2,1,0,0) ×(n+1)
blocks (26,1,2,1,1,0) ×(m+1)
pairLoop (23,1,2,2,0,0) ×(P+m)
plainPair (24,0,0,0,1,0) ×P
plainWord (23,1,2,3,0,0) ×P(n+1)
xor (5,0,0,0,0,0) ×(nm+Pn)
eq/le/lt (5,1,0,0,0,0) ×(9+1+(m+3)+1+n+nm+Pn+(nm+Pn)+2P+1+2+4+vt+2P+3).
Tariffs U=(1,0), X=(4B+4+4p,2), A=(5B+3+4p,B), G=(B+2,0), L=(B+1,B), K=(3,2). Add 1 work for entry. Example n=3,m=1,d=3; generator111, witness coefficient1/word111, lower words000,111.

The four proposals are exact mathematical allowance arithmetic, not physical limits. Independently compute for 09 one-edge cost1 with n=2, 11 triangle n=3,m=3,h=2,R=F=6,z=1,M=6 (or recalculate exact M from bound input supplied by coordinator), 13 as above, 20 triangle. Determine what number you would allow and why it is or is not yet a proved command. Do not infer final proof closure from this page (frozen before source join); all wider domain claims require actual source induction.
