# 0268: expected, written before REPORT.md was opened

Claim. Vertices are the residues mod 17. Colour {i,j} red when i-j is a nonzero square, else blue. No four vertices have all six
pairs of one colour. Hence R(4,4) (the least n such that every red/blue colouring of the edges of K_n has a one-coloured K4) is at least 18.

What proves it by hand
- -1 = 16 = 4^2 is a square, so the colouring is well defined and symmetric. Squares: {1,2,4,8,9,13,15,16}. Non-squares {3,5,6,7,10,11,12,14}.
- x -> ax+b with a a square keeps the colours and moves any red edge to {0,1}.
- A red K4 on 0,1 needs its other two vertices in S meet (1+S) = {2,9,16}. Differences 7, 14, 7: all non-squares. So none.
- x -> 3x exchanges the colours, so there is no blue K4 either.

What a program must show: for the exact 17 x 17 table A of this graph AND its complement, that no 4-set is a clique, by a search
which is itself shown to be complete. A returned 1 alone says only "the program returned 1 on that input".

Values derived beforehand
- 136 pairs: 68 red, 68 blue; degree 8. Each edge in 3 triangles, so 68*3/3 = 68 triangles per colour.
- cliques of size 0,1,2,3,4 per colour: 1, 17, 68, 68, 0. Total 154.
- 4-sets: C(17,4) = 2380. One-coloured triangles: 136 out of 680, the Goodman minimum: (680*3 - 17*8*8/2)/... check: two-coloured
  triangles = 17*64/2 = 544, 680-544 = 136. Agrees.
- A blue twin run need not cost the same: relabelling by 3 changes the order of vertices, so an ordered search may look at other edges.
- Upper bound R(4,4) <= 18 is separate (R(3,4) = 9, so R(4,4) <= 9+9); value 18: Canadian Journal of Mathematics 7, 1955 (from memory).

What can go wrong with the run
- wrong table; table not symmetric; both runs on the same colour; wrong n; search that skips sets; a "1" that also means "bad input".
- a program that tests only one triangle of the table would not see asymmetry.
- the price is a function of the input if there is no early exit; with an early exit a planted K4 changes it.
