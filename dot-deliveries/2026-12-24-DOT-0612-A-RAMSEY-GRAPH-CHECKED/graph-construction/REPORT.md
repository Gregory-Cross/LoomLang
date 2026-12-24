# Graph witnesses and independent host check — PASS (mathematical finite checks only)

All three classical/published constructions generated independently from mathematical rules, in `GRAPHS.json` as `[n,s,t,rows]` with bit j of integer row i = edge. All 940 staged public-input entries matched SHA-256. Mathematical literature consulted only as SOURCES.md records. No external graph archive or data download. Graphs are not a novel Ramsey lower bound.

**Host exhaustive results (run on Linux by Dot, not evaluator/compiled Loom).** The independent checker imports no constructor. It checks type, size, diagonal, symmetry, then enumerates every s-subset and t-subset and checks unordered pairs. Python stdlib only, 4GiB virtual cap, 60s, shared flock; no caps reached. Exact expected witnesses for all three one-edge flips were found, no tuning; red/blue count the complete census, not just first witness.

|n|red/blue edges|red/blue forbidden subsets|red/blue size k−1 sets|red/blue full index-scan calls|anchored red/blue scan calls|
|---|---:|---:|---:|---:|---:|
|5|5/5|0/0|5/5|15/16|5/6|
|17|68/68|0/0|68/68|447/430|79/69|
|42|435/426|0/0|1148/1170|13324/14676|not cyclic|

42: all 850,668 five-subsets per color independently checked, with 1,607,420 and 1,712,621 pair probes (short-circuit mismatches), plus size-four census. Red degrees 19..22; blue also ≤22. Approximate Python wall time for the entire host 42 healthy check 0.632s, flipped 0.750s, environment-specific; no Loom timing claim. Full scan calls total31/877/28000, anchored totals11/148 (2.82×/5.93× fewer model calls). Anchoring applies to each color of circulants because any monochromatic k-set can be translated modulo n so one member is0. The Exoo 42 graph fails the exact circulant test, so anchoring would be unsound without extra verified symmetry.

|one edge added|forbidden red/blue sets|first red witness (zero-based)|red/blue separate scan calls|
|---|---:|---|---:|
|n5 (0,2)|1/0|0,1,2|4/15|
|n17 (0,3)|3/0|0,1,2,3|5/415|
|n42 (10,31)|3/0|8,9,10,30,31|7475/14580|

Search calls are model counts for the exact include/exclude forward-index recurrence frozen with lead before inspection, not executed Loom program counts or invoices. It tests k=0, out-of-positions/fewer positions than remaining, empty shifted candidate mask, and include if current candidate bit is set. For each include intersect candidate mask with chosen vertex's color row; all future positions > chosen index. The result witness is always checked against exhaustive count. The blue separate scan is not needed when a red spoil already found, but retained for complete independent comparison. Complement mask includes diagonal bits; since chosen indices strictly increase, no diagonal can be used as a second member. The actual input still requires diagonal zero and full symmetry.

**INFERENCE, proof of search:** Invariant: chosen set A contains distinct indices all <i and all pairwise of requested color; C's remaining bits at j≥i are exactly potential extensions adjacent to all A in that color. For any completion either i is absent (skip) or present (include, provided bit_i C; intersection filters future adjacency). k=0 realizes A; i≥n, n−i<k, or empty remaining C with k>0 makes completion impossible. Induct on n−i. The first-found set is genuinely monochromatic; no witness returned means no completion. A tighter optional prune is popcount(C>>i)<k, but not used by this frozen index-scan model. A universally conservative bound on calls is 2^(n+1)−1 since every recursive call increases i and there are at most two per node. A more useful bounded-k bound is (n+1)·sum_{j=0}^k binomial(n,j) (each state identifies a unique pair (A,i), branching terminates at size k). Forecast gave degree-based healthy inclusion-state upper counts and separate scan/skips; observed calls below pre-result bounds. Actual Loom meter includes more work for validation, shifts, masks, row get, calls, etc.

**INFERENCE, Ramsey implication:** Define R(s,t), for positive s,t, as least N such that every N-vertex simple undirected graph has an s-clique or independent t-set. Existence follows by standard induction R(s,t)≤R(s−1,t)+R(s,t−1), base R(1,t)=R(s,1)=1; pick a vertex and partition other points into neighbors/nonneighbors. The property is monotone in N by restricting to induced N-vertex subgraphs. Hence one checked n-vertex counterexample implies R(s,t)>n (if R≤n, restrict to R vertices, contradiction). One spoiled candidate does not constrain R(s,t) in the opposite direction. Known upper bounds are independent literature, not this run. For malformed graph input, refusal carries no Ramsey consequence. Search correctness alone is not actual evaluator correctness; lead proves the Loom link independently.

See FREEZE.md, FREEZE.sha256, construct.py, check.py, RUN.log and RESULTS.json for exact evidence. Native Loom and compiled measurements, formal theorem and actual program allowance are NOT RUN by this helper and assigned to lead/other helper.
