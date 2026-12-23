# Places where only the evaluator speaks, or where the page needs a step

Written by `classify.py`. Class (a): outcome, place and reason follow from the page. Class (b): the outcome does, but the stored reason or place is only the evaluator's.

| Class | refused | reports |
|---|---|---|
| a | 50 | 11 |
| b | 7 | 0 |
| c | 0 | 0 |
| d | 0 | 0 |

## Class (b)

| Document | Only the evaluator's | Stored words | Why | PROPOSED sentence |
|---|---|---|---|---|
| a-call-names-a-definition | place | `program: unknown definition absent at /program/definitions/absent` | the words name /program/definitions/absent, a place the document does not have; the error stands in f.x | "A message for a document error gives the reason in the evaluator's own words. Neither the words nor the place are fixed, except the byte and the pointer of a reader refusal and the number of grounds." |
| equal-cases-in-the-pool-are-refused | place | `program: two pool references hold one value: the pool is interned by content at /pool/k` | the words name k, the later one; c is as right | the same sentence |
| offered-and-literal-walks-share-one-bound | place | `program: the walk of the admitted roots reached its bound of 100000 entries at /pool/x0` | the label x0 is where this walk stands at visit 100,001; another order names another label | the same sentence |
| reserved-grounds-have-a-bound | reason, place | `program: the walk of the admitted roots reached its bound of 100000 entries at /pool/x15` | the words speak of a walk of 100,000 entries; there are 18 labels, and what is too many are the 131,072 grounds. The label x15 comes from the evaluator's memo | "An excess of one of the three bounds is a document error with a message of its own, never the count of grounds. Which label it names isn't fixed." |
| the-pool-has-no-cycle | place | `program: pool reference t holds itself at /pool/c/4` | t -> c -> t: the words name t and the slot of c; c and the slot of t are as right | "Which entry of a cycle, or which of two equal entries, the message names isn't fixed." |
| there-is-no-reading | reason | `program: a start has the B8 pool or a B13 reading, not both at /reading` | the words blame the pool list; the page refuses the member reading itself and says of builtin_pool "This list does not select the B8 reader" | none needed; correct the stored words, or: "A member `reading` or `statement` is refused on these names whatever else the document has." |
| there-is-no-statement | reason | `program: statement belongs to a start with a reading at /statement` | the words say that statement belongs to a start with a reading; the page refuses the member itself | as for there-is-no-reading |

## Class (a), but the outcome needs a step

| Document | What is missing | PROPOSED sentence |
|---|---|---|
| a-grant-is-required | TWO READINGS: "a required grant object" (E3-a) makes it a document error; "Configuration refusals cover an absent required grant" (PROGRAM-INPUT.md) could make it the report missing-required-grant | "A document without the member `grant` is a document error. The ground missing-required-grant is for a limit that is absent from the grant object." |
| a-number-is-no-string | the page states the requirement but not that a breach is a document error; that follows from the fallback of PROGRAM-INPUT.md ("no report ... is a tool error") | "A node, pattern or pool entry of another form, and a value of another kind than the one named here, is a document error. So is another export or scope, and an entry with another number of parameters." |
| a-numeral-in-quotes-is-no-natural | the page states the requirement but not that a breach is a document error; that follows from the fallback of PROGRAM-INPUT.md ("no report ... is a tool error") | "A node, pattern or pool entry of another form, and a value of another kind than the one named here, is a document error. So is another export or scope, and an entry with another number of parameters." |
| add-is-written-as-prim | the page states the requirement but not that a breach is a document error; that follows from the fallback of PROGRAM-INPUT.md ("no report ... is a tool error") | "A node, pattern or pool entry of another form, and a value of another kind than the one named here, is a document error. So is another export or scope, and an entry with another number of parameters." |
| an-initializer-does-not-see-its-own-let | only the order "evaluate the initializer, bind it, evaluate the body" gives the scope; subjects, else, arms and rule bodies have a sentence, an initializer has none | "An initializer does not see the binder of its own let." |
| the-entry-has-one-parameter | the page states the requirement but not that a breach is a document error; that follows from the fallback of PROGRAM-INPUT.md ("no report ... is a tool error") | "A node, pattern or pool entry of another form, and a value of another kind than the one named here, is a document error. So is another export or scope, and an entry with another number of parameters." |
| the-export-is-b | the page states the requirement but not that a breach is a document error; that follows from the fallback of PROGRAM-INPUT.md ("no report ... is a tool error") | "A node, pattern or pool entry of another form, and a value of another kind than the one named here, is a document error. So is another export or scope, and an entry with another number of parameters." |
| the-scope-is-serial-root | the page states the requirement but not that a breach is a document error; that follows from the fallback of PROGRAM-INPUT.md ("no report ... is a tool error") | "A node, pattern or pool entry of another form, and a value of another kind than the one named here, is a document error. So is another export or scope, and an entry with another number of parameters." |

## A dropped check that the exit code does not show

Decided evaluator with that one check taken out, called as the runner calls it.

| Document | Dropped | Exit 2 with | Stored words show it |
|---|---|---|---|
| a-form-of-three-bytes-that-is-too-long | utf8-overlong-3 | `program: the key differs from the document's batch and start at argv[1]` | yes |
| reader-no-control-byte | control-byte | `program: the key differs from the document's batch and start at argv[1]` | yes |
| reader-no-leading-zero | leading-zero | `program: start document: noncanonical natural at byte 278 (/pool/n)` | yes |
| reader-no-leading-zero | leading-zero-both | `program: the key differs from the document's batch and start at argv[1]` | yes |
| reader-no-overlong-form | utf8-overlong-2 | `program: the key differs from the document's batch and start at argv[1]` | yes |
| reader-nothing-after-the-document | trailing | `program: the key differs from the document's batch and start at argv[1]` | yes |
| reserved-grounds-have-a-bound | ground-bound | `program: the start has 131072 pre-entry faults; the pages fix no order among them, so no report is defined` | yes |
| there-are-no-result-maps | e3-members | `program: result_maps belongs to a supplied-membership start at /result_maps` | yes |
| there-is-no-guard-mode | e3-members | `program: result_maps belongs to a supplied-membership start at /result_maps` | yes |
| there-is-no-reading | e3-members | `program: a start has the B8 pool or a B13 reading, not both at /reading` | **no** |
| there-is-no-statement | e3-members | `program: statement belongs to a start with a reading at /statement` | **no** |

10 documents.
