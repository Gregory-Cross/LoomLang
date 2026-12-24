# Independent page-only reader 0605

Exact measurement/PAGE.md SHA-256 ef436b253fc6d797f6789aba3271c0e0fd58b1f8c8dd57f026fb1e8534643f01 verified before reading. The separate E3 rival source and forecasts were frozen beforehand. No packed implementation, proof, measurements or author's rival source read. Hand review only.

For the displayed 4x4 graph, the six edges are (0,0),(0,1),(1,1),(1,2),(2,2),(3,2). M=[0,1,2,4] selects three distinct left-right edges and leaves left3 unmatched. A=3 has bits0,1; B=4 has bit2. All rows <16, each M entry <=4, both masks <16. Left0/1 cover their four edges; remaining two rows have row AND B =4. For selected (0,0),(1,1), exactly the left endpoint is covered, for (2,2) exactly the right endpoint. Unmatched left3 not covered; Used becomes 1,3,7, and Used AND B=B. Right3 isolated. Both counts are three, so every matching has at most three edges. The given matching is maximum. Correct complete result1 by the page's mathematics.

Other hand controls:
- Change M[2] to1: row2 has no bit1 and right1 already selected; reject, graph maximum remains3.
- Change M[2] to4: only two selected edges but cover3; right2 is a covered unused right vertex, reject. This does not make the graph maximum2.
- Change A from3 to7: left2 and right2 both covered on matched edge (2,2); cover4 >3, reject.
- Change B from4 to0: rows2 and3 not covered, reject.
- Change row0 from3 to19: bit4 outside right set even though left0 covered, reject.
- Change M[3] from4 to5: outside sentinel/range, reject.
- G or M length3, extra field, or a non-natural leaf: not a valid certificate; a complete acceptance must not be1. The page differentiates admitted rejection (complete0) from pre-entry document refusal or incomplete run; it does not promise a malformed transport returns0.
- Empty graph l=r=0, G=M=[], A=B=0 should be a legal empty maximum certificate on the stated natural-domain conditions: no edge and no vertex cover required, M=C=0. This is a paper implication, not an actual run.

The alternative exact-one-covered-endpoint checking is genuinely equivalent to equal-cardinality on a valid matching and cover. For each selected edge, choose its covered endpoint(s). Distinct selected edges have disjoint endpoint sets. Each contributes at least one cover vertex, so total cover count >= matching size. Equality forces every selected edge to have exactly one covered endpoint and excludes every covered vertex not incident to selected edges. Conversely these two properties identify a bijection between selected edges and the cover, giving equality. The page's unmatched-left check, and final right covered bits subset of Used, implement this direction assuming the other stated bounds and validity. No explicit popcount required.

PASS WITH ONE WORDING NIT: "All naturals; G and M each length l" is best read as l,r,A,B and every element of G,M natural, whereas G,M themselves are tuples/lists. The displayed input makes it clear; this is a clarity nit, not a semantic discrepancy.

What a complete yes means: the exact submitted graph has the submitted valid maximum matching, certified by its submitted valid equal-size cover, not that the external finder is trusted or every certificate is accepted. Complete0 rejects this certificate, not the existence of a maximum matching; incomplete, admission refusal, physical cap or cut is neither. The page explicitly distinguishes logical paid work, construction, records/bytes/time and external representation conversion, so no universal speed or memory claim follows. No actual run performed in this page review.
