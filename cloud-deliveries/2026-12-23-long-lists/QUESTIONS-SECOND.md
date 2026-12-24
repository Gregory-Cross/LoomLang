# Questions met while writing second.py

Each entry: the place, what is unclear or silent, the reading taken. None of these stopped the work.

## PUT.md

1. **X1-f, holds_reached.** "A wrong kind has the one pair [w,0]" stands without a condition, while "[] when refused for work" stands before it. Taken: a wrong kind refused for work has [], paid or stopped under the hold it has [[w,0]].
2. **X1-f, at a stop before the quote.** The rows for holds_reached, holds_released, requested and deficits don't mention it. Taken from E3-h: holds and fragments [], requested and deficits null, pending_primitives [] when no frame is open.
3. **X1-f, "requested, deficits: as in X1-d".** X1-d gives no deficits for a wrong kind refused for work. Taken: requested [w,0], deficits [w−W,0], as for get.
4. **X1-f, Quote.** It isn't said whether put_price stands also in a line that is then refused for work. Taken: yes (work is read from the headers alone).
5. **X1-d 3, X1-f PositionCheck, order.** The digits of i are read in PositionCheck and c comes from there, but the ConstructionCheck comes later. Taken: a line refused for construction has the whole PositionCheck fragment, with in_range true and c. No ConstructionCheck fragment stands when c fits (as in E3-b, "a size that fits writes no such fragment").
6. **X1-f, FullHold for the case outside.** c is 0, so [w,0] replaces [w,0]. Taken literally: replaces is there, holds_reached is [[w,0],[w,0]].
7. **X1-f, Stage of inside.** "header {kind "tuple", arity j}" has exactly these two members, unlike an operand header.
8. **X1-f, base/placed/index.** For a value that is zero the reference is ["canonical","natural-zero"]; for V a bare none, placed is the reference of the admitted none. Not said, but only one reading seems possible.
9. **X1-d, two puts of which one is the operand of the other at the same written site** (through recursion). The visit is counted after the operands, so the inner one has the lower number. Taken from the header of EDITION.md; X1-d agrees.
10. **X1-e, B14.** "also behind lets" is taken as in E3-d: only the bodies of lets are peeled, not initializers, and not through calls.

## EDITION.md, places that the output here depends on

11. **E3-e, projection of a cut.** Is stop only {"axis":…}, or has it more? Taken: only the axis (and only the cause for an interruption, which the page says).
12. **E3-e, failure.** Taken: exactly {"held":[],"payload":{"definition":…,"arguments":[…]}}.
13. **E3-e, terminal.stop of an interruption.** outstanding_at_stop for before-quote and commit isn't given as a pair. Taken: [0,0]. No axis and no limiting_scope in it. committed_prefix and committed_pair at commit include the event itself.
14. **E3-c, names of the empty tuple and the none.** "Reuse equal rooted constants first": taken as rooted through the offered input, the literals of all definitions (also dead ones) or builtin_pool. An equal pool entry that is off root gives no name, and the value is then ["builtin",…].
15. **E3-d, one choice redeclared.** Uses of a name without unique resolution add no ground, but the declaration gives one already. So the sole cause can be built-in-choice-redeclared.
16. **E3-d, walk bounds.** No page here says how passing a bound is answered. Taken: refused. More than 100,000 visits is over the bound; every label on a path counts as a visit, naturals too.
17. **E3-a, entry with rules.** Only SHEET.md says plainly that the entry may not have rules; E3-a has "one plain unary entry". Taken: document error.
18. **E3-a, "Preserve PI's name restrictions".** PROGRAM-INPUT.md isn't among the pages. Taken, from WRITE.md and E3-a: names not empty, no site or parameter called entry, no site and parameter of one definition with the same name (also with rules). No limit on other signs, such as dots, in names. Two binders in scope with one spelling refuse a local that reads it.
19. **E3-a, PI's reader.** Which JSON is accepted isn't given. Taken: refused are repeated members, numbers with a sign, point or exponent, true and false as numbers, control characters below U+0020 (also escaped), lone surrogates, invalid UTF-8. Other escapes are accepted.
20. **E3-a, offered.** Taken: exactly one handle; the map may have more. Every entry of the map must name a pool label.
21. **E3-c, jumps.** Second.py reuses the frame below at every tail call, not only at a self call. That can't be seen in the output: the frame below already names the Commit that supplies the value, and calls have no open frame after their quote.
22. **RECORD.md** calls the member `reference` of a wrong kind or an outside get by the same name as that of a formed value; here it is the reference of the admitted none, as the Stage table says.

## Left out

- Profiles other than a3a-pair, a3b-pair and x-put-pair: answered with refused, where the page would give a report for an unknown or unresolvable profile. For a3a-pair the ground missing-operation-row is there, but untested.
- The grounds of the selection (visit-zero, unknown-occurrence, structural-selection), which only linked-exact counts. All other grounds of the table in E3-d are there; tested by hand are undeclared-choice, case-number-out-of-range, incomplete-case-coverage, missing-required-grant and a pair of grounds.
- Private-structure lines and all members that weren't asked for, so no check of them.
- The limit of 8,000,000 bytes, which E3-a gives to compiled images only.
- An answer of more than 400,000,000 characters: the projection is then null, with a message on standard error (E3-e calls such a run incomplete).
- JSON nested so deep that Python's own reader gives up is refused. Depth of calls, pools and values has no such limit.
- `python3 second.py --why` writes the ground of each refusal to standard error; it doesn't change the output.
