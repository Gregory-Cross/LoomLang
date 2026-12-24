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
