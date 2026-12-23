# 0318 — Second proof of the inv = maj representative theorem

**PARTIAL — independent finite proof of the theorem succeeds, with the original review's specific finite certificate still unverified.** An author-side reconstruction of the layer/state/growth algebra, eliminating ambiguous adjacency by a universally safe restriction, closes a 37-state-set inductive proof with 197 transitions. The trimmed certificate has 144 state memberships in 42 distinct triples, and a separately written checker confirmed all 636 target-state obligations. A constructive test checks 271 representatives, one for every partition of n=1..12. No cap reached. The specific external review's 19-state/32-state cores, 30-set graph and support.py were not bound and are NOT RUN. Not a review or acceptance of the earlier Dot 0298 count/program, not an independent external reader, not a proof-assistant or installed Loom run. Literature: exact theorem NOT FOUND in bounded primary-source search, no novelty claim.

SOURCE: 17 complete staged input binding hashes match the public Git blobs at the named commits (INPUT_BINDINGS.json). Acquired by coordinator from verified public repo objects; worker independently rehashed all 17 before reading. The external review REVIEW.md and EXPECTED.md are the only substantive mathematical inputs used. The reviewer supplies a new proof idea (nested layers and growth), independent of the earlier Dot counts. The old tables and program were not opened or reused for this derivation. Only the new theorem and anticipated nesting statement are within scope. External literature accessed separately in mathematical terms, as explicitly requested.

INFERENCE: PROOF.md is the short standalone proof with compact table, and REFEREE.md assesses each proof obligation and a concrete unsafe-adjacency separating case. The abstract state formula is exact. Safe growth maps deliberately require the outside swap position never to adjoin any inner position, independently of the current inner word. Existence of enough such maps is established by the independent closed graph (no original core assumptions). The phase graph covers even/odd counts of 2s/3s, including absence, and each larger residual cycle using a 4..7 starter then growths by four. Fixed points append at the end. Thus the closure proves all n, not just the bounded sample.

## Executed evidence

SOURCE: FREEZE.md and seal before the direct small-gadget enumeration and finite closure; no unbounded general solver or prior table. In the first prescribed box (|x|≤4,|h|≤3,|z|≤12), all eight starting types are covered, closure terminates with 37 rows / 197 labeled edges. Allowed outer words: 3 of type (2,2), 2 of type (3), 40 of type (3,3), 6/24/120/720 single cycles of lengths 4/5/6/7. Distinct affine maps per respective operation: 15/8/159/17/70/232/674, and 21 restricted growth maps. 1,196 total. Complete raw CLOSURE.json/MAPS.json preserved. Runtime 4.743s includes construction of finite witnesses n≤12; 120s and 400-set cap not reached.

SOURCE: SIMPLIFY-FREEZE.md before separate 90s desk simplification. Goal-only states fail 80 of the original containment edges: a universal zero-to-zero proof with this graph does not follow. Greedy support trimming preserves each original transition, shrinking the 5,093 memberships to 144 in 37 rows, maximum 9 states per row. Six rounds, reported 1.484s, no cap. TRIMMED.json retains graph and exact memberships. Not claimed optimal or computer-free.

SOURCE: VERIFY-FREEZE.md before independent finite reader (verify.py imports neither producer nor trimmer). Results: 1,196 maps checked by their permutation/cut/swap words and independently recomputed constants, 37 nonempty goal rows, exact 197 phase edges, 34 root-state witnesses satisfying their base equations, 636 edge target obligations with explicit valid predecessors and 146 used map witnesses; includes complete root coverage for 8 types. ROOT-WITNESSES.json, EDGE-WITNESSES.json, USED-MAPS.json are direct finite membership/transition witnesses. FINITE-TABLE.md gives compact row/phase/state IDs and transitions. Original specific reviewer core data not needed and not verified.

INFERENCE: an induction on permitted operations follows from these witnesses. Each target state has a concrete predecessor within the source set and a legal map that reaches it. The set of alternatives may contain several words, but every word belongs to the same partition. Root witnesses guarantee base existence; every goal row gives at least one inv=maj word. The length-independent exact map and extreme-label invariant justify use of the same table for arbitrary N. Inclusion pruning is monotone.

## Constructive test from independent words

| n | Partition count | Explicit witnesses checked |
|---:|---:|---:|
|1|1|1|
|2|2|2|
|3|3|3|
|4|5|5|
|5|7|7|
|6|11|11|
|7|15|15|
|8|22|22|
|9|30|30|
|10|42|42|
|11|56|56|
|12|77|77|
|Total|271|271|

INFERENCE: WITNESSES.tsv holds a construction per partition, with exact zero-based word, inv and maj. A separately written multiplicity-vector partition enumerator and direct independent permutation/type/statistic computations verified the table; no reuse of earlier enumeration/counts. This is bounded corroboration, not an alternative all-n proof.

## Literature and further proof options

LITERATURE.md records generic query list, primary source URLs/access date, exact scopes and access gaps. Foata–Schützenberger exchanges statistics without preservation of cycle type; Gessel–Reutenauer enumerates descent set/cycle type, not inv; Loth et al. moments, Shareshian–Wachs maj/excedance on cycle type, Gessel–Zhuang other cycle statistics, Swanson's Roselle product on S_n do not immediately imply support on the diagonal per conjugacy class. No exact statement found; not novelty. The finite table now fits a compact presentation; wholly analytic proof remains open here. LOOM-PLAN.md specifies the small witness reader rather than enumeration, and a conditional rough work estimate. No Loom/native execution.

## Bounds and replay

All finite Python checks ran serially under the shared lock and a 1GiB virtual address bound, standard library only. No cap reached. COMMANDS.md supplies replay. No Git or private-computer changes, no new search over arbitrary n, no independent external review.
