# How many colours does a graph need?
K4 has four vertices with every pair joined. Give them colours 0,1,2,3: four are enough. Because every pair is joined, three cannot suffice. The colouring and the joined set are together a certificate of the exact chromatic number.

Give Loom [n,k,rows,colours,clique]. For K4 this is [4,4,[14,13,11,7],[0,1,2,3],[0,1,2,3]]. Each row is a natural with one binary digit per vertex (digit j is 1 iff joined to j). First check the row widths, no loops and symmetry; then check colour range and that every edge joins different colours; finally k sorted distinct vertices, each pair joined.

Answer 1 means the evidence proves the number is k. A return of 2,3,4 or 5 means respectively malformed shape/kind, invalid graph, invalid colouring or invalid clique, in the check's first-failure order. A stop for insufficient allowance is no answer, even for correct evidence. A failed witness is not a disproof of the claimed number.

The path P5 needs two colours and has an edge as its two-clique. K3,3 likewise. The Petersen graph has a proper three-colouring and an odd cycle but no triangle, so no matching-size clique certificate exists for its correct number 3. This program checks evidence, never searches for it.

For K4 the measured exact work/construction price is (10028,643). The logical E4 draft theorem refers to the same resolved graph, not a claim that every physical run completes. The usable size-only allowance applies to bounded ordinary certificate fields; an arbitrarily wide malformed row cannot be covered by n,k alone.
