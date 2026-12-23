# Expected, written before the author's report, checks and translator were opened
Read so far (SOURCE): PROGRAM-INPUT.md (document form, names, nodes, patterns), the edition 3 page, and the author's NOTATION.md with its example texts (the definition of the notation).

1. Identity on the graph (entry, definitions, sites, patterns) should hold for every well-formed document if all names are quoted as JSON strings. I expect trouble at: names equal to keywords (`read`, `-`, `else`, `end`, `root`), names with separators `= , : ( ) # .`, the `-` used for "no else", U+2028 and other line breaks of Python's splitlines, integers in Python (`int` accepts `_`, `+`, leading zeros, other scripts' digits; at most 4300 digits by default).
2. Identity on whole documents cannot hold through the text alone: NOTATION.md says pool and allowance are outside. The text has `const`, so either the pool is partly in the text or it is dropped. Expected lost: context, admissions, offered, grant, selection, schedule, compound pool entries. Must be refused or said aloud, not silent.
3. text -> program -> text should NOT be the identity: comments, tuple labels, imports, `again` and `comparebranch` are spellings with no place in the document. One pass should give a normal form that is then a fixed point.
4. Order: definitions, sites and pool entries are objects; the evaluator keeps the pool's written order. If the inverse sorts, records could change (order of definitions and sites should not matter for the record, the pool order might).
5. A reader can guess costs wrong at: `comparebranch` (one line, two sites), `again` (looks like a loop, pays a call), tuple labels (look like a record), a site name that looks like a cached value but pays at each evaluation, `const` that costs nothing until read, sites written but never reached.
6. Malformed texts: duplicate site, duplicate definition, two entries, missing `end`, unknown word, trailing characters should all be refused. I expect at least one silent acceptance.
7. Records: a document rebuilt from the text with the original's outer members should give the byte-same record under both observers.
Wed Dec 23 12:07:14 UTC 2026
