# EXPECTED (0359), written 2026-12-23T10:44:15Z
Read so far: brief, language edition, PAGE.md, first 40 lines of REPORT.md. NOT yet read: PROOFS.md, PRICE-PROOF.md, checker.py, PROGRAM.json, fixtures, scale scripts.

## What must be true
1. Accept "planar" only if: every edge row is (u,v) with u,v<n; the 2m darts are partitioned by the vertex rotations, dart d sits at its own tail; the supplied faces are exactly the orbits of sigma∘alpha, each once; the component labelling is true; per component V-E+F=2 (isolated vertex F=1). An inequality in the right direction would do as well: F over-counted or C over-counted is the dangerous side. V-E+F=2C is false-accepted if F is too large (an orbit listed twice or split) or C is too small (two real components under one label with one label's Euler sum hiding a torus: V-E+F = 4 for two spheres, 2 for sphere+torus).
2. So the forest must prove *connectedness inside each label* (one root per label, real edges, strictly decreasing depth). Wrongly *merged* labels must be refused or harmless; wrongly *split* labels (C too large) raise the right side and are harmless for soundness.
3. Accept "non-planar" only if 5 (6) distinct branch vertices, 10 (9) paths whose edges exist, consecutive, interior vertices distinct from all branches and one another across paths. For K3,3 the bipartition is right and every one of the 9 pairs has a path.
4. Every graph (loops, multi-edges, n=0, m=0) has an accepted certificate.
5. Wrong kind at any position: refusal value, not a failure of the run, or a documented run end.

## Cases I expect to be missed
- sum-of-Euler masking between components; two roots under one label; root whose parent edge is unused junk;
- a loop's two darts at one vertex counted once; bridge face with both darts; parallel edges in a path (same edge used by two paths implies same ends, caught by interior/branch rules except for the direct branch-branch edge used twice for two pairs: impossible as pairs differ);
- path of length 1 with bad ends; path interior vertex equal to a branch of no path;
- m>0 rows unused by the K-witness with endpoints out of range: silently accepted?
- owner map entries pointing to a place that does not hold the vertex;
- rows that are longer tuples, natural-number codes that alias (dart = 2e+side with side>1);
- author's tests not noticing removal of arity / index-range / redundant guards.

## Price
Work linear in n+m with full reads, or quadratic if tuples are rebuilt or scanned. The page's n=235 edgeless limit at 10^7 against path 1672 suggests a quadratic term with a big constant per component (component table n x something); expect ~180 n^2 = 10^7. Expected formula: exact in shape parameters.

## Would make me RETURN it
Any accepted false claim; an honest certificate refused; a wrong exact price figure on the evaluator; a stated bound exceeded; a headline not covered by evidence.
