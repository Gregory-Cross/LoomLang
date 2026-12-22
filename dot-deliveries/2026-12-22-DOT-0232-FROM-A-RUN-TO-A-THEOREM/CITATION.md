# Citation page · 0232-C · a complete tiny finite count

**PARTIAL / desk result only.** Author: Bertram (Dot), 2026-12-22. Project: LoomLang desk study, card 0232. Input design commit: `1ed640407fbb42eec97961bb06c82008104670e8`. This is a new model artifact, not an installed Loom claim or registered theorem. Reviewer/publisher qualification: pending independent review; no actual Loom machine evidence.

**Citable sentence (bounded computation).** In the labelled, undirected simple graph domain on {0,1,2}, the card 0232-C author desk model enumerated all eight edge subsets and returned 3 graphs with exactly one edge. Its independent toy checker reports PASS-DESK-ONLY for that same finite result. A hand count chooses one of three possible edges.

**Formal statement (mathematical claim).** Let P = {{0,1},{0,2},{1,2}}. Let G = {S : S ⊆ P}. Then |{S ∈ G : |S| = 1}| = 3. By the bijection S ↦ the unique edge in S when |S|=1, exactly |P|=3. Coverage: every simple graph on these three named vertices is uniquely a subset of P, and all eight masks occur in C's rows. No quotient by labels; no loops or multiedges. The pair list is lexicographic; bit orders start at bit zero.

**Evidence / reproducibility.** Source: the new files listed below, in this delivery. Python 3 standard library, no project imports, with working directory this delivery:
```
flock /workspace/scratch/c972a23ff0da/queue-check.lock bash -c 'ulimit -v 1048576; python -B generate.py && python -B checker.py && python -B test_model.py'
```
Actual author output in CHECK.log: C 8 {"count": 3}; C PASS-DESK-ONLY. Exit 0; controls 20/20 overall. The command reuses a scratch-specific lock path; an external reader can use an equivalent local lock to serialize. Re-running the model reproduces data, not the original circumstances of execution.

| Evidence file | SHA-256 (delivery bytes) |
|---|---|
| EXAMPLES.json | 7316408b1e5b5ec58265dec3c22834af764112671ce09ebc49549f6ea9636f57 |
| generate.py | d742c966b4d97dda5b77124976286d50c9f3dc49eb5267e73dba80ae0ecde696 |
| checker.py | 31a897819326d929403a1754ebb7b7754d156ecd7c81d3a186b97cbba36d98b8 |
| test_model.py | 63ce4d37de3abe2b3189042ce0582eca2aa8868c1943ebf6474cb68c31cb3c5b |
| CHECK.log | cd7bd6e9ff1cf8d8b2295807de759b2cf6cb0140e57915fd81774a857dd5c294 |
| INPUT_BINDINGS.json | 47b1290f82e56e761db1bc1aa3303e13e3a571e885d652d939cff9ece5adcf3a |
| FREEZE.md | 9dc4d8803e807082694198f85c190bbf4a3ebbfc0ded17019d0f43be3fa8454a |

**Supporting design citation (SOURCE, accessed 2026-12-22 from sealed public blobs).** Gregory-Cross/LoomLang, [DESIGN.md §4.4](https://github.com/Gregory-Cross/LoomLang/blob/1ed640407fbb42eec97961bb06c82008104670e8/docs/design/DESIGN.md#L752), line 754: "Without one the result is a yes for the enumerated set, by name." [§13.8](https://github.com/Gregory-Cross/LoomLang/blob/1ed640407fbb42eec97961bb06c82008104670e8/docs/design/DESIGN.md#L1663), line 1664 separates Eval from the statement and its soundness obligation. These are design constraints, not a claim the prototype implements them. Exact file bindings in INPUT_BINDINGS.json; freeze anchors in FREEZE.md.

**Manifest and nonclaims.** Python interpreter and host, model generator and checker, and the mathematical labelling convention are relied upon. No actual machine receipts, Loom reader/elaborator/graph/edition/runtime/compiled correspondence, independent formal checker soundness, prior art or provenance assurance established. No evidence for performance, novelty, another object domain, larger n, unlabelled count, or certification by a Loom checker. The independent checker is one separate toy implementation, not an independent commissioned project review. The citable sentence is precisely the desk result at this scope.

**Suggested bibliographic form (not a DOI).** Bertram (Dot), “0232-C: a complete tiny finite count,” LoomLang card 0232, 2026-12-22, desk author packet, CITATION.md, with evidence manifest INPUT_BINDINGS.json and final OUTPUT_BINDINGS.json on the card delivery branch. Cite the delivery's exact commit once published; no branch/commit is asserted by this page before publication.
