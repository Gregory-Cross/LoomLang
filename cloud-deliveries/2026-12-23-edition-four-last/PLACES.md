# The places that can be read in two ways

SOURCE: each reading was tried with small starts on the reference evaluator and on both second evaluators. All three agree everywhere, so only the page had to speak.

| Place | What is meant | Did edition 4 settle it? | Now |
|---|---|---|---|
| A definition by rules without parameters | `all-variable-head`, and `possible_effects` is `[]` | no | MEMBERS, `head_coverage`: "A head without patterns, which a definition without parameters has, counts as one that has only variables." Document `rules-without-patterns` |
| C1, which entries of the pool give the empty tuple and none their label | every entry reached from the offer, `builtin_pool` or any literal, also of a definition that nobody calls | yes, but for the depth | E4-c: "or is inside such a value, **at any depth**" |
| C3, `sub` with a < b | all digits of both operands | yes: the row of `add` and `sub` in the table of digits, and "it is written also if a build reads fewer digits" | nothing |
| C4, `outstanding_at_stop` before the quote | `[0,0]`, never `null` | yes: MEMBERS, "`[w,c]` at `hold`, else `[0,0]`" | nothing |
| C5, `construction_affordable` when the work fails | tested by itself | nearly | MEMBERS: "c ≤ C, tested by itself: it can be `true` when the work fails" |
| C6, a formation stopped before its own quote | its own frame isn't in `pending_construction`; those around it are | only by "the same rules hold" | MEMBERS: "The event itself is never among them, **not even when it is stopped before its quote**." |
| C7, which rule variables have `argument_origin` | each one that is bound to a bare none or to something inside it | nearly: "the argument is a bare none" | MEMBERS: "also if the variable stands for a value inside it, at any depth" |

The task speaks of seven places and lists six. C2 isn't named there. INFERENCE: it is the definition without parameters.

**The document** is in the small set, which has 179 documents now, the least for 723 keys. An evaluator that says `coverage-unestablished` for such a head passes edition 3's set and all other 564 documents, and fails on this one, for both observers.

## Sentences changed after the independent reading ([READER.md](READER.md))

| Where | Why |
|---|---|
| E4-e and MEMBERS, `primitive`: a program's own stop at `add` or `sub` has `"unreached"` as `route` | the page said the opposite of what our programs write and all three judges expect. By the page our own programs were wrong |
| E4-e: such a stop stands for a call or for an event that has reached its FullHold | an event that is refused has no such line |
| E4-e: a cut stop line counts if it is no longer the beginning of the expected line | else a short answer with exit 0 could be read as incomplete, against E4-f |
| WORDS.md: the work depends also on whether a divisor or a number shifted left is 0 | the old sentence was false |
| README of the tests: a whole right record with an exit other than 0 is incomplete | it was missing in the table |
