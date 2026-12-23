# Notes of the reading of E4 (ten starts)

Status: PROPOSED notes of one reader. No expected record was seen. "Different bytes: yes" means that two careful readers could really have written different records.

## Places that left a choice

1. **`activation` of a rule binding** (MEMBERS, `source` "Local, of a rule"; `substitution` of `selected`). The table says only "number". The page on `private-structure` says that in `rule-selection` the activation "is the caller's, and the callee's stands in `callee_activation`". So inside `substitution` one may read 1 (the caller, as in the line around it) or 2 (the callee, where the body reads the variable). Taken: 2, in `substitution` and in the later `source`; the two must be equal ("The members of `source` for a local of a rule"). Start: matched-rule, lines 9 and 10. Different bytes: **yes**. Proposed gloss: "the callee's activation, also inside `rule-selection`". The same gloss is missing for locals of a let and of a branch, but there only one activation is possible.
2. **`child` of a pending frame** (MEMBERS, `pending-primitive`, `pending-argument`: "the occurrence being evaluated"; `pending-construction`: no gloss). If the child is an analysis or a let, the priced event below it has another occurrence. While `d.n9`, the subject of the analysis `d.n5`, is read under the tuple `d.n2`, `child` can be `n5` (written child) or `n9` (occurrence being evaluated at that instant). Taken: `n5`, since `position` is "of the child" and `site` of an operand is "the written child". Start: bare-none, line 9. Different bytes: **yes**, though `n5` is much the likelier. Proposed: "the occurrence of the written child being evaluated".
3. **`payload_depth` in the accesses of a match** (MEMBERS: "A constructor pattern reads the header, then the payload's reference, and with no child pattern the payload's header, one depth further."). "one depth further" can go with the last item only, or with the payload in general. Taken: header 0, payload reference 0 (it is read from the case itself), empty payload header 1. Start: matched-rule, line 9. Different bytes: **yes**, small risk.
4. **`bound_at_prefix` for a branch and for a rule.** Glossed only for a let ("commits when the let was extended"). Taken: commits when the branch or the rule was selected (2 in branch-payload; 8 in matched-rule, the call's commit included). Different bytes: hardly.
5. **`observed` for `different-tag`.** `expected` has the order "choice, count, number"; `observed` is only "list". Taken: the same order, `["order",3,2]`. The projected and header orders are different ones (choice, number / alternative, choice, count). Different bytes: hardly.
6. **Variable patterns.** The text says what a constructor pattern reads. It does not say that a variable pattern reads nothing. Taken: no access. Different bytes: hardly.
7. **`paid_event` in `ready_arguments` of a refused call.** Clear from the table; the pages of E3 ("At each ready quote, including a refused call") agree. No choice.

## Silent or awkward, without effect on the ten records

- MEMBERS, tables by row: labels are capitalised by machine, so "**A ≠ b**" and "**A = b**" stand for a ≠ b and a = b, and "Top.entry", "Tuple.form", "Divmod.short", "Literal.read" are not the row names. In a text that separates capital from small letters this is a flaw.
- EDITION, table of digits: "the highest place at which x and y differ" is clear, but the row for `and`, `or`, `xor` must be read twice: size pass from min(t,v)−1 down to c−1. For xor of 6 and 1 operand 2 has no range in the size pass and one in Stage. I read it so.
- MEMBERS, `let-extension` has no `visit`, while analysis and rule lines have one. Followed as written.
- MEMBERS: "An object has exactly the members listed for it, in the order listed" does not hold literally for Stage (`phase` is told in a sentence) and for `private-structure` (common members in a sentence). The rule of sorting settles both.
- The pages name files that a reader of this folder does not have (`cases/`, `runtime/a4_nat.h`, `members/table.py`). None was needed.

## Where the example or an old page was used

- EXAMPLE.md was used to see the look of a line. For let-shared-division the first four lines have the same members as the example's; no disagreement between text and example was found.
- E3-EDITION.md was needed for: prices of the old rows (`compare` 25/2, `tuple.form` 5/3, `get.inside` 3/0), the binder names (`d.n0`, `d.n0.b0`, `f.r1.y`), the ordered trying of rules, and `p` and `T` of `compare`. EDITION sends the reader there ("Read a4-pair as a3b-pair in E3-a to E3-e").
- No other old page decided a value.

## Values worked out

| Start | Event | a, b | R, p, T, γ | w, c | Ending |
|---|---|---|---|---|---|
| matched-rule | compare 7, 2 | 3, 2 | 3, 4, 16, 1 | 25, 2 | greater |
| | divmod 7, 2 | 3, 2 | 7, 4, 35, 53 | 100, 6 | ⟨3,1⟩ |
| | shr 2, 2 (near) | 2, 2 | 1, 4, 16, 3 | 24, 1 | 0 |
| | get, index 0 | – | – | 3, 0 | 3 |
| bare-none | or 3, 1 | 2, 1 | 2, 4, 16, 6 | 27, 2 | 3, then bare none twice |
| | tuple of two none | – | – | 5, 3 | returned |
| branch-payload | and 7, 3 | 3, 2 | 2, 4, 16, 8 | 31, 2 | 3 |
| shl-5-3-C | shl 5, 3 | 3, 2 | 6, 5, 20, 9 | 40, 6 | construction short by 1 |
| divmod-0-0-F | divmod 0, 0 | 1, 1 | 3, 4, 0, 1 | 6, 3 | ⟨0,0⟩ |
| ruled-call-refused | xor 6, 1 | 3, 1 | 3, 4, 16, 8 | 31, 3 | 7, then the call short of work by 1 |
| let-shared-division | divmod 7, 3 | 3, 2 | 7, 4, 35, 53 | 100, 6 | ⟨⟨2,1⟩,⟨2,1⟩⟩ |
| and-5-none-W | and 5, none | h 3, 1 | 0, –, 0, 1 | 5, 0 | work short by 1 |
| divmod-7-0-WC | divmod 7, 0 | 3, 1 | 3, 4, 0, 1 | 8, 3 | both short by 1, stop for work |
| xor-6-3-W | xor 6, 3 | 3, 2 | 3, 4, 16, 8 | 32, 3 | work short by 1; S = {3}, D = {0} |

Method: every event, number, name and range was decided by reading. A helper only filled constant members, repeated a typed value where the record repeats it (site from definition and occurrence, `publication` from Stage, `settled` as `unreserved` for the (1,0) events), sorted keys and printed.
