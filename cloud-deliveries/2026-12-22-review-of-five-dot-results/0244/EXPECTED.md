# 0244 · What I expect, written before opening PROOF.md or the report body

Known at this moment: the headline claim in the task card, and, by accident, the last lines of the author's FREEZE.md
(a directory listing printed them): the author's primary measure is equality of a *normalized* structure, "no wire format
equivalence asserted". Pages and reference sources read first: MATCH.md, UNMATCHED.md, CASES-MATCH.md, EDITION.md (E3), REFERENCE.md,
PROGRAM-INPUT.md, reference/ocaml/src/program.ml 6212-6484, compiler/m2/runtime/a1_records.c.

## What the pages fix (SOURCE)

1. First match: least written rule whose whole head matches; positions in parameter order; stop a head at its first failure (MATCH.md).
2. The private evidence of a match: chosen rule, its substitution, and for EACH rejected earlier rule the first failing position and
   the discarded tentative bindings. Of a non-match: definition, obtained positions, each rule's failure. Refused quote: "unreached".
3. The reference writes more than MATCH.md asks: per rejected rule and for the selected rule a list `accesses` in order (pattern-header, 
   pattern-payload-reference, empty-payload-header), failure reason (non-case / different-tag / non-empty-payload) with depth, and in every
   binding the activation, argument, paid event, prefix, position, depth, rule number, binder spelling. EDITION.md 110 fixes the bytes: 
   sorted keys, compact, array order kept, one LF. EDITION.md 116 asks for exact canonical bytes per recorded comparison.
4. The compiled runtime (a1_records.c) has no rules yet and writes no matcher row. So the only byte witness is the reference.

## What must hold (INFERENCE)

- Every field of the row is a function of (rules, argument vector, header/slot facts at the paths the scan visits, call frame data).
  So a faster matcher that learned all those facts, in any order, can write the same bytes, by replaying each rejected head over the facts.
- Hence overlap of heads is harmless IF the matcher retains, for each rejected head, all facts up to that head's own first failure in
  scan order. A tree that learns "head 1 fails" from position 2 without having looked at position 1 has too little.
- The row's `accesses` then speak of the ordered scan's logical reads, not of the reads the fast matcher did. The pages say "Physical tag or
  reference access needs evidence at the actual phase". Whether a replayed access list is an honest record is a question of meaning
  that no byte check settles.
- Winner alone is too little: needs two arguments with the same winner and different evidence. Smallest: a head of one rule before a variable
  head, arguments that fail it for different reasons (other tag / no case).
- Winner plus arguments (values still at hand) IS enough, since evaluation is a function: one can re-scan. The claim must say this.

## Smallest cases that could break it

- p=1, r=2, `c0(x)`, `y`: argument n versus c1(..): winner 1, substitution alike in form, other failure.
- p=2: head (x, c0): discarded binding of x although position 2 fails. Lost when only tests are kept.
- nullary constructor pattern `c0` against c0(non-empty): third failure reason, extra header read at depth 1.
- one reference at two positions (sharing): facts by reference or by position; bytes must still name the position.
- all heads fail; no rules at all (admission refuses); refused quote (no read may occur).
- a shared test that fails in head 1 at depth 0, and is the second test of head 2.

## Expected of the numbers

- Fresh read saving comes from overlap only; it grows with r. One rule: saving 0 (no path is visited twice in one head).
- A lower bound 2^r can only hold for a tree WITHOUT sharing (or for the number of distinct failure vectors), not for time per call.
- The comparison is only strong if the scan and the path side do not share a matcher function.
