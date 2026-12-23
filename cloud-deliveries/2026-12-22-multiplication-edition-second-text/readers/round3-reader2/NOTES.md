# Notes of the reader

"Real" = two careful readers could write different bytes from the text. "Small" = one reading is clearly better, but the text does not say it outright.

## Places in the rule match (MEMBERS, start matched-rule)

1. **Real · `payload_depth` of `pattern-payload-reference`.** "A constructor pattern reads the header, then the payload's reference, and with no child pattern the payload's header, one depth further." Readings: (a) only the payload's header is one deeper, so the payload reference has depth 0; (b) everything about the payload is at depth 1. The member's own row says only "from 0". Took (a). No page in the folder shows such an access; E3 says only "depth from zero".
2. **Real · `reference` of `pattern-payload-reference`.** The row says "the value read". Readings: the case whose slot is read, or the payload. Took the case, by analogy with `payload-reference` of `analysis-select`, where `reference` is the subject and `obtained_reference` the payload.
3. **Real · `activation` in "Local, of a rule"** and so in `substitution`. The value column is empty. The rule-selection line itself has the caller's activation (1). Readings: the callee's (2) or the line's (1). Took 2, from the callee's local that shows the same members and from MATCH.md ("in the new callee activation, try heads").
4. **Small · A variable pattern has no access.** Only the constructor pattern is described under "An access of a match". Took: a variable writes nothing in `accesses`. The text should say so.
5. **Small · After a wrong tag nothing more is read.** The same sentence as in 1 describes header and payload reference without the condition "if the tag fits". Took only the header for rejected rule 0; decided by E3-c, "Test kind and full tag before descent".
6. **Small · `bound_at_prefix` of a rule or branch binding** has no value text. Took the commits at the time of the selection line (8, and 2 for the branch). For a rule the commit of the call is included.

## Pending lists

7. **Small · `pending_arguments` in the body of a called definition.** "Frames of callers stay in the list while a callee runs." Readings: the call that is running stays; or only calls whose arguments are still being evaluated stay. Took the second from the preceding sentence ("the calls whose arguments are being evaluated"), so `[]` for the five events in `f` of matched-rule.

## Names and values that were decided by combining sentences

8. Small · `activation` in a let's or branch's `source` has an empty value column. Only activation 1 exists in the starts, so no effect here.
9. Small · `publication` "has the same members and values without `phase`". `get.inside` has an inner `phase:"Stage"` in the item of `accesses`. Kept it there; removed only the outer member.
10. Small · Zero operand in `operand_headers` and `divisor_classification`: `reference` is `["canonical","natural-zero"]`, `source.literal` is the label `v0`. The text settles both.
11. Small · `requested` in Quote of a paired row that is refused: `[w,c]` with both numbers. Settled by the table; the refusal does not change it.

## Contradictions and other remarks

12. No contradiction between text and EXAMPLE.md was found. I used the example only to compare the member sets of the entry, literal and `divmod.funded` lines; they are the same.
13. MEMBERS says at the top "in the order listed" and then "Sort the members ... by the bytes". In `private-structure` the common members are listed in a sentence and the others in tables, so there the list order is not the order of the record. The last words of that paragraph ("the record has all of them in one order") mean the byte order. No byte effect.
14. EDITION points to files that are not in the folder (`cases/`, `runtime/a4_nat.h`, `members/table.py`). None was needed.
15. Old pages used to decide: E3-EDITION (5, also the price rows of compare, tuple, get, add), MATCH.md (3). DIVISION-PRICE agrees with table E4-b for 7:3 and 7:2 (w = 100, c = 6).
16. The prices of the old rows (`compare`, `tuple.form`, `get.inside`, entry, reads, call) are only in E3-b. EDITION says so only through "read a4-pair as a3b-pair".

## What I computed

| Start | Priced row: work, construction | Ending |
|---|---|---|
| matched-rule | compare 25,2; divmod.funded 100,6; shr near 24,1; get.inside 3,0 | returns 3 |
| bare-none | or 27,2; tuple 5,3 | returns the pair of two nones |
| branch-payload | and 31,2 | returns 3 |
| shl-5-3-C | shl 40,6 | construction, short by 1 |
| divmod-0-0-F | divmod.zero 6,3 | returns ⟨0,0⟩ |
| ruled-call-refused | xor 31,3; call 1,0 | work, at the call |
| let-shared-division | divmod.funded 100,6; tuple 5,3 | returns ⟨⟨2,1⟩,⟨2,1⟩⟩ |
| and-5-none-W | and.wrong-kind 5,0 | work, short by 1 |
| divmod-7-0-WC | divmod.zero 8,3 | work (both short by 1) |
| xor-6-3-W | xor 32,3 | work; S = {3}, D = {0}, sufficient |
