# A largest bipartite matching, checked with rows as numbers (E4)

A matching chooses edges with no shared endpoints. A vertex cover chooses endpoints meeting every edge. If a matching uses k disjoint edges, any cover needs at least k vertices. A valid matching and cover of equal size therefore certify that no larger matching exists. The checker returns 1 for that claim, 0 for a rejected certificate. Zero does not mean no maximum matching exists. An incomplete run or pre-entry document refusal is neither answer.

## A four-by-four example by eye
Left and right places 0,1,2,3. Rows are 3,6,4,4 in binary (least significant bit is place0): edges of row0 are to0,1; row1 to1,2; row2 to2; row3 to2. Matching [0,1,2,4] chooses 0→0,1→1,2→2; 4 means none. Cover A=3 names left0,1 and B=4 names right2. Every edge is met: rows0/1 covered by left, rows2/3 by right2. Three disjoint edges and three covered vertices prove maximum size3. Right place3 is isolated. Exact packed certificate is:

    [4,4,[3,6,4,4],[0,1,2,4],3,4]

The fields are [l,r,G,M,A,B]. The scalar fields l,r,A,B are naturals; G and M are tuples of l naturals each. Each row is below 2^r; each matching entry m<r names a right vertex, m=r means none, m>r is invalid. A<2^l, B<2^r. The row membership, uniqueness, full cover, equal size and bounds are checked, not assumed. Change M[2] to 1 (not a row2 edge and a repeated right) and the certificate is invalid; this does not change the graph or its true maximum. Separately, a bit outside the right side is invalid even if the cover would hide it.

## Find a proposed certificate
Use standard Python and the exact earlier 0591 finder, wrapped for packed graph data. This is untrusted production outside Loom's paid allowance: only the checker licenses it.

    # graph.json contains [4,4,[3,6,4,4]]
    python -B finder.py graph.json certificate.json

To run the exact packed checker, keep the complete measurement folder together, copy this page there, and use that folder, including packed.json, plain.json, old0591.json, reader-rival files, start.py, measure.py, run-own.py and finder0591.py. On Linux use the exact regular E4 reference evaluator built from the public base and final last-lines-four patch1 (source identity in COMMANDS.md/SOURCE-MATCH.log). Supply actual paths for it and the existing shared build lock:

    python -B run-own.py certificate.json /path/to/evaluator /path/to/shared.lock

Or use the explicit printed certificate by saving it into certificate.json. Complete result 1 means a largest matching has been certified; complete 0 means the submitted certificate was rejected. The finder might choose a different maximum matching/cover pair; that is fine. The run reports ordinary projection result, selected committed-pair accounting, record bytes/hash, time and limits. It uses 10^15 logical grant on each axis, 4GiB evaluator VM,60s +2s kill,2GiB stream,8MiB line. No raw private events retain. A full result is not a separate installed, compiled or independent run guarantee.

## Why packed checking avoids some repeated work
One bit tracks each right place. For a left place outside A, its entire row must satisfy row AND B = row. A matching entry selects one existing edge, and a growing Used mask detects collisions. A selected edge must have exactly one covered endpoint, and unmatched places may not be covered. At the end all selected right-cover places must be used. Every covered vertex is then associated with exactly one disjoint matching edge, and every edge of the matching has exactly one cover endpoint. This is the same mathematics as equal cardinalities, without an explicit popcount. See formal theorem and allowance report for actual proof standing.

A good E3 checker can be sparse rather than repeatedly searching an edge list. The two independently designed E3 forms (inverse matching map versus marked sparse edges) are separate measured rivals, along with old 0591. Representation conversion costs and record-layout differences are separate from paid loop costs. The table reports actual work/construction/lines/bytes/seconds on same graph/certificate across forms and identifies any incomplete/capped rows. No claim packed wins in every sparse or tiny case.
