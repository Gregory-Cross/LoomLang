# Expectations, written before opening the author's proofs, checks or program

Time (UTC): 2026-12-23T12:08:14Z

What must be checked for a claim (H0, H1, H2) of a finite 2-dimensional complex X with V vertices, E edges, T triangles:

1. The complex is well formed: every edge is a sorted pair of different listed vertices, no edge twice; every triangle is strictly sorted, not twice, and all three faces are listed edges.
2. d1 d2 = 0 with the signs +,-,+ of the faces, taken from the complex and not from the certificate.
3. H0 = Z^c: a forest F with V-|F| components that has no cycle AND spans every component (each other edge joins vertices of one tree). If spanning is not checked, c is too large; if acyclicity is not checked, c is too small.
4. H1 = coker of d2 restricted to the non-tree rows (E-|F| rows). Needs a unimodular certificate for the normal form: U M W = D with U and W proved invertible over the integers (inverse given, or determinant plus/minus 1 proved), not only over Q.
5. Rank r of D: torsion entries are > 1, sorted by divisibility, units left out and counted; Betti b1 = E-|F|-r, b2 = T-r; H2 is free.
6. Edge cases: no vertex, no edge, no triangle, forest = all edges (0 rows), T = 0 (0 columns), all-zero matrix.
7. Shapes of every part of the certificate: tuple lengths, integer kind, no extra field, no other kind (none, cases).

Where I expect a gap:
- a triangle whose edge is not listed, or is looked up with a wrong index (a miss read as "tree edge" gives a zero row);
- isolated vertices, 0-row or 0-column matrices, where a loop runs zero times and a shape check is skipped;
- order of the non-tree edges: harmless for the group, harmful only if a row is dropped or doubled;
- pivots -1, torsion list containing 1, 0 or a negative number, or without divisibility;
- kinds: a wrong kind should be refused or stop, and the page must say which;
- the price bound: proved for all accepted inputs, or measured on ten shapes only; dependence on integer size.
