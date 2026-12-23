# Ten least useful observed diagnostics (subjective author scores, before → proposed)
Three marks: wrong rule / location / useful repair. Source actual texts and example IDs in OBSERVED-MESSAGES.tsv and logs. Separate subjective ordering; independent reader's grades in reader/GRADE-R2.md.

| Example | Why weak, marks before | New wording or direction |
|---|---|---|
| names-262144 | Stack overflow 0/0/0: valid document, no location | Real defect fixed, no diagnostic needed on this case. Do not claim unlimited name length. |
| reserved-grounds-100001 | 0/1/0 calls fault count a walk | Reserved ground-count limit exceeded (100000); inspect faulty root descriptors and alternatives at path. Implemented. |
| offered-walk-100001 | 1/1/0 says generic admission walk | Offered/literal path-visit walk limit exceeded (100000); use fewer offered/literal path visits at path. Implemented. |
| reserved-fresh-100001 | 1/1/0 obscures distinct labels | Reserved distinct-label walk limit exceeded (100000); use fewer distinct reserved labels at path. Implemented. |
| reader-PROFILE | 0/0/0 misleading fallback B8 | Name received profile, fallback parser, descriptor path and recognized spellings. Implemented; no change in route/record. |
| shape-profile | 0/1/0 typo on otherwise simple start reports missing fixture key | PROPOSED: same missing required member at fixture_key; include received profile and state route requested qualified key. Not implemented; this test does not enter primitive diagnostic. |
| reader-DUPPOOL | 1/1/0 no other label | Duplicate pool content at second (earlier label two); keep one reference and redirect uses, at path. Implemented. |
| reader-PRIMSHAPE | 1/1/0 only length | Expected 3 elements, found 4; prim is [tag, operation, [left, right]] at path. Implemented. |
| reader-ARITY | 1/1/0 no expected/actual | Call f expects 1 got 2; match declared parameter count, with call vector pointer. Implemented. |
| selection-both | 1/0/0 gives total but no remedy | PROPOSED: 2 independent pre-entry faults; check grant, admission, choice/branch/head and linked selector rules. No preference between grounds. Never list unverified individual causes. Not implemented. |

Uniform proposed form: problem and small exact facts; valid repair direction at existing location. Preserve exact byte/Pointers, syntax priorities and semantic report causes. Never dump document/program body. Exact path can itself be long; existing PI path convention still applies. Profile list static; duplicate label/profile names quoted, not document copies. A future display-length budget for extremely long invalid locations/labels is a contract decision, not silently imposed here.
