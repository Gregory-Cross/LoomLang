# Expected, written before the author's checks were opened (card 0285)

Read so far: EDITION.md, QUESTIONS.md, REFERENCE.md, BYTE-CASES.md of edition 3. Not read: the author's report, scripts, answers, results; the evaluator's source.

## What I expect from the pages

1. Three endings of a refusal (E3-d): a document error (exit 2, no records, no count); one ground (exit 0, one line, category, cause, locus); several grounds (exit 2, exact count, no records). A fourth, separate: the live-primitive screen (B14) after zero grounds, exit 2, no records.
2. The table has 21 causes: 3 configuration, 17 admission, 1 profile.
3. On a3a-pair a written analysis or a ruled definition is itself a ground (missing-operation-row). So the causes that need one can never stand alone there. Those are nine: undeclared-analysis-choice, duplicate-branch-number, branch-number-out-of-range, incomplete-case-coverage (analysis); empty-rule-definition, rule-head-arity, duplicate-pattern-variable, undeclared-pattern-choice, pattern-alternative-out-of-range (ruled). 21 - 9 = 12 can stand alone on a3a-pair. The B14 screen for an analysis result can never be reached there either.
4. On a3b-pair the nine stand alone and missing-operation-row is unreachable.
5. The three selection causes count only under linked-exact. Ordinary admits those documents.
6. visit zero with an unknown occurrence is 2 grounds. visit zero on a let is 2 grounds too (visit-zero, structural-selection).
7. Missing W, C or both is one ground. W=0 is present and no fault.
8. Case faults in a rooted value count once for each root path, so one bad label reached through two slots is two grounds.
9. A document error hides all grounds. A document with one error and several grounds reports only the error.
10. A healthy neighbour must be exit 0 and more than one record; the last one is a projection.

## Where I think errors are likely

- Neighbours that differ in more than the one fault, or that are refused for another reason.
- "First-seen" document errors: two errors in one document; only one is named. The name of the message is not fixed by the edition.
- Case faults: wrong choice count together with ordinal out of range. The descriptor ground and the ordinal ground are independent ("Independently test the ordinal against the stored count").
- Repeated paths, a literal read at two sites (two literal roots, so two grounds).
- Locus of a selection: whole triple. Handle: the whole offered vector. declaration_position from zero. "Omit unavailable fields".
- An unused definition or disconnected site must still be judged (whole document before the screen).
- choice names with marks `.(),⟨⟩` are refused only when declared, not elsewhere.
- Schedule targets: an unknown or structural target, visit zero or unknown phase is a document error, not a located ground; the order between it and the grounds is likely silent.
- Byte size limit and LF framing belong to the image offer, not to the evaluator's program-stdin. The compiler's reader may add its own limits (sizes, depth, digits).
- Duplicate JSON keys, leading zeroes, negative or fractional numbers, lone surrogates, BOM: PI 15's reader rules; json parsers in Python and the evaluator may differ.
- JSON integers for selection visit or grant above 2^63.

## How I will judge

Every document is run from its exact hex under its stated observer and under the other one. A candidate counts only if it is refused, the message names its own fault, and its neighbour with just that fault mended is accepted. Differences are sorted: author, silence of the pages, evaluator.
