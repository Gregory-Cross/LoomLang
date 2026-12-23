# 0297 expected answers, written after REPORT.md only

Clock: 2026-12-23T04:17:54Z

Only REPORT.md was read (it contains the tables, so the table is not blind; the method below does not use it).

## Mathematics (INFERENCE, own derivations)
- p = 4n - 2m, m = adjacent pairs. So p is even, p <= 2n+2, equality iff tree.
- Blocks: edges partition, sum |B| = n+b-1. So sum p(B) = 4(n+b-1) - 2m = p(G) + 4(b-1). The formula holds, also for n=1 with b=1.
- Bridge ab between A and B: a becomes a cut cell iff |A|>1; it is new iff it was not one in A. Perimeter falls by 2. The remark holds.
- Trees, n>=2: cut cells = n - leaves. n=1: 0.
- T tetromino and line: p=10, c=1 and 2. Square: p=8, c=0.
- Redelmeier branches: each target is reached once, since branches first differ on "u in T" or "u not in T". Needs: F avoids T, new neighbours exclude S, U and F.
- Growth: remove a leaf of a spanning tree.
- A list of A(n) distinct valid classes is complete only if A(n) is taken from outside.

## Encoding 2048+x+64y
- Cells (x,y),(x',y') get a wrong equality or adjacency only if dx is about 64 with dy = -1. The nearest false adjacency is dx=63,dy=-1 (code difference 1) or dx=64,dy=0 (difference 64): lattice distance 64, so 65 cells.
- False equality needs distance 65; frontier cells of a set of n-1 cells are at distance <= n, so again n>=65.
- Half-plane: (64,-1) and (-64,1) look like 2048; both need 65 cells.
- PREDICTION: right for every n<=64, first wrong at n=65 (row of 64 plus the cell above its left end). The report's domain 1..14 is then a choice with large slack, not where the encoding breaks. Scaled test: put width w for 64; first wrong n should be w+1.

## Program
- n=0: the test k+1=n is never true, so I expect endless growth, ended only by the allowance. Not a wrong table.
- Tuple or case as input: failure at the first comparison or arithmetic.
- The answer is a histogram; the record shows that this program gave it, not that the shapes are all shapes. Completeness is the reader's proof.
- Starts n=1..6 should end with the histogram of the table, W, C and events as in the report's section 6, eight activations at most.
- Exact allowance should succeed; one less on either axis should be exhausted.

## Checks planned
1. Own table by bounding boxes: all k-subsets of each w*h box as bit masks, touching four sides, connected by mask flood, cut cells by low-point search; n=1..11. Totals against the published totals; plants.
2. Own certificate check, all rows compared as sets with my enumeration; plants.
3. Evaluator, both observers, streamed records; prices, activations; exact and one-short allowances.
4. n=0, tuple, case inputs; own small interpreter of the start document with width 64 replaced by small w.
5. Literature: fetch and compare quotations; search for prior tables.

## Correction, appended 2026-12-23T04:23:09Z
I expected a failure for a tuple or a case as input. The evaluator instead ends with the *result* option.0(<>) (the none) after 7 events, W 24, C 3: Compare gives none on a wrong kind, and an analysis of a non-case returns none. See run_inputs.log.
