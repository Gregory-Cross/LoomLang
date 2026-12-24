# Independent projection shape reader: PASS WITH NITS

Read only delivery/E4-schema.json and review-public-projection.md before freezing six original hand-written lines (five required specimens plus one separate semantic control). No archive examples copied. Frozen predictions and all input hashes in reader-freeze.sha256, verified after testing. Generic checker examined/executed only after freeze; no full start or complete record supplied.

| Case | Hand-written specimen | Expected shape | Actual generic shape |
|---|---|---|---|
| 1 | ordinary natural result 17, one natural-payload access | YES | YES |
| 2 | linked-exact unmatched failure with arguments 29 and ⟨4,4⟩; first argument one read, second header/slot/read/slot/read including repeated same reference | YES | YES |
| 3 | linked-exact interruption with cause reader-cut, no accesses, selected debit [0,0] and available [7,2] | YES | YES |
| 4 | ordinary projection containing both result23 and work-stop | NO | NO: projection exclusive members |
| 5 | linked-exact result31, selected debit present but available missing | NO | NO: projection conditional members |
| 6 (separate control) | ordinary construction stop, yet one natural-payload projection access | YES in generic schema, NO by PAGE | YES: shape only |

Three valid-shaped examples are locally page-consistent, not claims of actual run correctness or correspondence to a start. Failure example contains number as JSON number only for whole argument, tuple as text with no spaces, each duplicated child read twice and ordered failure_argument values. Cases4,5 are clean schema violations. Case6 reveals the exact limitation: public-projection page says private_projection_accesses for a stop must be []; schema currently uses array(projection_access) with no root dependency stop→[] at that member. It therefore accepts a line explicitly impossible under the page. This is an easily expressible conditional shape/value invariant, not a difficult arithmetic-semantic proof. If the intended schema coverage includes stop access emptiness, add a conditional requiring constant [] (or equivalent constraint). Otherwise list this exact omitted rule as outside shape coverage. This does not make shape YES an exact record YES.

Actual command: import check_line from delivery/check_shape.py, load E4-schema.json, read each frozen raw line, record returned boolean and reason plus SHA256. All six shape predictions agreed; three locally valid accepted, two shape-invalid rejected, one page-invalid accepted by shape-only checker as predicted. Checker SHA256 75082f279e3bf1c0334d63965396672904087acd7d68f6e551df3b9d6ca333d1; digest-only results reader-results.jsonl SHA256 6fa5eb4911f89cb3b19e8ff58195a2ee496026f2770d986f43d9e5c67e82ad28. No evaluator/native/whole-record semantics established. Original specimens at reader-specimens.jsonl SHA b9f13ce0d088516b06d634c629954e0e1de6aca1838a7340edd3c64665eecf91.
