# Six frozen bounded selections

Label sets are 0,...,n-1 unless stated. Sizes and bounds below predate all new results. Elementary control answers are hand-derived or independently obtained by the two procedures, not literature table endpoints. No literature endpoint known in admissible sources.

| Priority / ID | Exact table | Hand control / next previously unseen author case | Bound method 1 / method 2 | Fastest personally known applicable method |
|---|---|---|---|---|
| 1 T | labeled trees count by (leaf count, diameter, all unordered vertex-pair distance sum) | n=4 / n=5,6 | C(C(n,2),n−1)≤3003 / n^(n−2)≤1296 | Prüfer enumeration; no quicker joint formula known |
| 2 Y | fixed connected unit-square polyominoes modulo translations only, by (boundary-edge perimeter, articulation-cell count) | n=3 / n=4,5,6 | all anchored rectangle occupants w+h≤n+1, at most sum C(wh,n) < 200,000 for n≤6 / neighbor growth ≤4n times prior fixed count (hand upper bound 4^(2(n−1)) for normalized shapes using a walk of length 2(n−1); at n=6 expansions from n5 ≤20×4^8) | neighbor growth; no quicker joint formula known |
| 3 S | set partitions by sorted block sizes and crossing count of arcs joining consecutive elements in each sorted block | n=4 / n=5,6,7 | Bell≤7^7=823543 / Bell≤7^7 | restricted-growth or block recursion, no quicker joint formula known |
| 4 A | affine plane F_q² 5-point subsets by (number collinear triples, number unoriented finite-field directions used) | q=2 with 3 points (control) / q=3 with 5, q=5 with 5 | C(25,5)=53130 / same number through row selections (partial states < 2,000,000) | direct subsets; no quicker joint formula known |
| 5 P | permutations with inversion count = sum of 1-based descent locations, counted by sorted cycle lengths | n=3 / n=5,6,7 | n!≤5040 / n!≤5040 | word census or cycle construction; no quicker cycle-refined conditional formula known |
| 6 M | joint multiset of left-map image sizes among commutative idempotent operations satisfying x*(y*z)=(x*y)*(x*z) but not associative | n=2 / n=3,4 | n^C(n,2)≤4096 / same labeled pair-fiber count | direct small table enumeration; no quicker joint formula known |

All upper bounds are on leaves/candidates and not operation counts; per-candidate operations bounded by small polynomial loops. Distinct generators reflect different decompositions, not just different loop ordering. A and M still represent the same sets/tables through bijective encodings (they are not mathematical independence in the strong sense of deriving a closed formula); report this common premise rather than hiding it.

Control predictions: T at n4: 4 stars (3,2,9), 12 paths (2,3,10). Y n3: six translation-fixed triominoes, all (8,1). S n4: one partition with two crossing arcs {{0,2},{1,3}}; others have no crossing. A q2,k3: all four triples have no collinear triple, all three directions. P n3: words 012,102,120,210 satisfy equality? Prediction check by hand: 012=(0,0), 021=(1,2), 102=(1,1), 120=(2,2), 201=(2,1), 210=(3,3). Thus four, with cycle lengths (1,1,1) once, (1,2) twice, (3) once. M n2: both off-diagonal choices associative, so zero.
