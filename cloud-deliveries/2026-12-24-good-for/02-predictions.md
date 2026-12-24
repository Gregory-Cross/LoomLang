# Attempts to mislead: predictions

Written before any of these was run. "option" is `option.0(⟨⟩)`, "no" is `truth.0(⟨⟩)`, for A 0.

| | A: attempt | Predicted |
|---|---|---|
| a1 | matching of 1 edge where 2 are possible, a right cover of 2 | 0 |
| a2 | cover of the right size that misses an edge | 0 |
| a3 | matching with an edge that the graph lacks | 0 |
| a4 | two matching edges that share an end | 0 |
| a5 | the same matching edge twice, cover of size 2 | 0 |
| a6 | cover with one point twice, so that the count fits | 0 |
| a7 | five parts instead of six | 0 |
| a8 | edges given as a number | 0 |
| a9 | an edge with three entries | 0 |
| a10 | an end outside the side | 0 |
| a11 | left side given as a tuple | 0 |
| a12 | the whole input a number | 0 |
| a13 | empty graph, empty certificate | 1 |
| a14 | sides of 2^4000 points, one edge | 1 |
| a15 | triangle, forced onto two sides 0,1,2 / 0,1,2, matching of 1, cover 1 | 0 |

| | B, rows as numbers: attempt | Predicted |
|---|---|---|
| b1 | wrong solution | no |
| b2 | right solution, but mode 1 | no |
| b3 | solution with a digit too many | no |
| b4 | a row with a digit too many | no |
| b5 | mode 2 | no |
| b6 | w a tuple | option |
| b7 | a row a tuple | option |
| b8 | three parts instead of four | no |
| b9 | the whole input a number | option |
| b10 | no unknowns, the equation 0 = 1, mode 1 | linear.1 |
| b11 | no equations, mode 0 | linear.0 |
| b12 | no equations, mode 1 | no |
| b13 | rows given as a number | option |
| b14 | x + y = 1 as 7, but n = 3 and w = 0 | **linear.0**: a true answer to x + y + z = 0, which nobody asked |
| b15 | the same in the version with bits: n = 3, row ⟨1,1,1⟩ | no |
| b16 | n = 10^30, no equations | stops, work ran out |
| b17 | an unsolvable system, certificate marks a row twice in thought: w for 0 = 0 | no |

| | C: attempt | Predicted |
|---|---|---|
| c1 | 341, which passes 2^340 = 1, with the right factors of 340 | no |
| c2 | 561, the same with the factors of 560 | no |
| c3 | 7 with 6 as a "prime" factor and a leaf for it | no |
| c4 | rows in falling order | no |
| c5 | claim composite, 1 · 7 | no |
| c6 | claim composite, 7 · 13 = 91 | composite.0 |
| c7 | n a tuple | option |
| c8 | leaf for 3 | no |
| c9 | leaf for 2 | prime.0 |
| c10 | n = 1 | no |
| c11 | 7 with k = 2 for the factor 2 | no |
| c12 | 7 with k = 6 for the factor 2 | no |
| c13 | one part instead of two | no |
| c14 | claim "unknown" for 7 | unknown.0 |
| c15 | a row of three entries | no |
| c16 | q a tuple | option |
| c17 | the certificate a number in place of a case | option |
| c18 | the prime of 100 digits plus 2, same certificate | no |
| c19 | the prime of 100 digits, one factor of n − 1 left out | no |
