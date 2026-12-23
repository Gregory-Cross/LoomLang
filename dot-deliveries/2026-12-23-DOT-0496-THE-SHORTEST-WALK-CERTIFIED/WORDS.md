# Shortest walks, for a mathematician
A directed edge has an integer weight, possibly negative.
Parallel edges are distinct.
A walk is an ordered list of edges meeting at their endpoints.
Its length here means the sum of their signed weights.
The problem is to compare every walk from s to t.
The certificate gives a potential P on vertices.
It also gives two masks S and T.
The source s belongs to S.
The target t belongs to T.
Every edge leaving S ends in S.
Every edge entering T starts in T.
The shelf requires both endpoints in both masks.
A vertex on an s-to-t walk belongs to S by induction.
It belongs to T by reverse induction.
Thus every edge of any competitor lies in the intersection.
For these edges check P(v)-P(u) ≤ w(u,v).
Signed values are pairs of naturals with one component zero.
Addition of signed weights uses two accumulated natural sums.
The inequality is checked using cross-addition.
No subtraction truncated at zero may stand for signed cost.
The finite branch requires P(s)=0.
It checks a specific list of edge IDs from s.
Each edge must start at the current vertex.
The witness has at most n−1 edges.
The witness finishes at t.
Its accumulated signed cost must equal P(t).
Summing the edge inequalities along any competitor telescopes.
Its weight is therefore at least P(t)-P(s).
The witness attains this bound and is shortest.
The proof also covers repeated edges and empty walks.
A negative cycle elsewhere does not affect the argument.
A relevant negative cycle would violate some inequality.
A too-long optimal witness may nevertheless be refused.
A bad potential may also cause a rightful refusal of a certificate.
Lean proves the telescoping theorem without extra axioms.
It checks the new lt and signed inequality computations.
All 25 shelf definitions have been compared, sites included.
The operational return bridge is still conditional.
The nine missing return obligations appear in Join.lean.
No claim is made about native execution or the other result tags.
