# Doubts of the blind reader (B1 to B8)

Sources: only the files of this folder. MEMBERS, DIVISION, descriptor and E3 have the SHA-256 that E4-a names. INPUT
(PROGRAM-INPUT.md) wasn't supplied; no start here needs it. `helper/` formats lines; prices, sets, ranges and courses were
decided by hand. The helper's common parts reproduce the page's example line (13 divided by 3) byte for byte; that line also
taught me the form, so it is no independent evidence for the members.
All eight starts enter; no document error, no ground, no screen; exit 0 each. No doubt below left me with an unforced guess.

## A. Two readings or sentences that pull apart, and these starts depend on it

1. **Route of `primitive` at a stop at `hold` (B6, line 4).** E3-h: "at a stop under the hold Add and Sub on two naturals have
   the route of the table". E4-a: "The four sentences after it hold for every sized row too", and "the seven do so too" in many
   rows, invite extending this to `shr`. MEMBERS: "with one exception taken over from E3: `add.natural` and `sub.natural` keep
   their route at a stop at `hold`". Chosen: MEMBERS literally, so `shr` has `"route":"unreached"`. Clear once found, but the
   rule is an unexplained asymmetry, and E4-a's table of changes doesn't mention it.
2. **Certified stop where all of D is 0 (B4, line 4).** "if the point and the lower end of a point and interval both become 0,
   D is the interval from 0 to the image of the upper end", and the upper end here is 0 too. So D = interval 0..0,
   `exact_deficit` 0 ("also if it is written as an interval with equal ends"), `minimum` 0 ("else D's lower end"),
   `classification` `sufficient`, `deficits` [null,0]. All follow, but from five places. A reader could keep `point-interval`
   (the certified section says "`minimum` is the point of D if there is one") or write null for `exact_deficit`, because S has
   no exact width. An example of this collapse would help; E4-i shows only the case where the ends stay objects.
3. **W in `b >= bits(W) + 2` (B4).** "W and C are what is left of them when an event is reached, not the grant." This decides
   the start: with W = 2 the stop is certified (4 >= 4), with the grant 5 it wouldn't be (4 < 5), and the whole fragment
   would differ. Unambiguous, but the sentence stands only in "Words"; the certified paragraph doesn't repeat it.
4. **Q1, still open (B7).** "`and`, `or` and `xor` pay R+1 steps". The page is "written as if each were yes", so gamma = 4 and
   w = 36. If the owner answers no, B7 line 4 changes (gamma, requested, holds, unreserved).
   Q2 and Q3 touch no byte here: B1 and B2 are refused before names are given, B8 takes the zero row.
5. **Name of the divisor and class at b = 1 (B8, last event).** "at b = 1 the zero mark decides. The name of the divisor plays
   no part". So the formed zero gives `divmod.zero`, method `zero-mark`, reference ["formed",1]. E4-c's sentence on "the
   standing zero" concerns only the first slot of the result; the event is refused, so it is never written.
6. **`p` in `divmod.zero` (B8).** "bits(2(a+b+2)), shown but not used". Shown as p = 4 with T = 0; `K` and `L` left out by
   MEMBERS. Someone with only the head sentence "L is only shown in the record" could write them.
7. **`canonical_zero` in B8.** The pool has no zero, though a zero is formed. "depends on the pool alone": left out.
8. **Digits of `sub` (B8, line 9).** E3-h gives `digit_reads`, and `accesses` in the Stage; E4-a's last table row replaces them
   by `digit_ranges` and "no `accesses`". I followed E4. Yet MEMBERS has, under Stage: "A `phase` inside another member, as in
   `accesses`, stays"; it means `length` and `get`, but it briefly looks as if arithmetic stages kept `accesses`.
9. **`requested` and `deficits` for a refused wrong kind (B5).** MEMBERS says when `requested` is [w,c] with "also if the event
   is refused for construction or stopped at `hold`", and then speaks only of sized rows for a refused WorkCheck. The work-only
   refusal isn't named there. E4-b settles it: "`requested` in the event's line is [w,c]" and "[w-W, 0]": [4,0] and [2,0].
10. **`shl` of zero, order of the size ranges (B3).** The table names operand 2 first, then operand 1. "The ranges stand in the
   record in the order of the table, from left to right" decides this against the instinct to sort by `position`.
   The Stage then has `[]` by "none if x = 0" with "if nothing is left the member is `[]`".

## B. Doubts that don't matter for these starts

11. DIVISION's price table writes only c and w for d > 0, a < b, and w = a+b+4 for d = 0. It agrees with E4-b (I checked the
    sums), but there are three places for one price: E4-b, DIVISION, descriptor.
12. E4-b: "ConstructionCheck is written only when it refuses", while the row "refused for construction" stands beside
    PairCheck rows that show `construction_affordable`. Clear, but the sized and paired forms are easily mixed.
13. For `shr.natural` far the table says "size pass: operand 2 ... The far row has no size pass", the descriptor puts the same
    in an `if`. Whether the "step schedule" of the far row reads digits of the amount isn't said other than through gamma = 1.
14. "S for 1 shifted left is that for 0 shifted left" and "exact_width is the number of S": for `shr` near and `and` a set may
    collapse to one member. For `and` with min(a,b) = 1 and a ≠ b the interval is 1..1; "also if it is written as an interval
    with equal ends" covers it.
15. A `commit` stop of a call to a ruled definition: "A call that is interrupted by the schedule has no such line, not even
    after its Commit". Agrees with E3-e. Not used.
16. "The *screen* of E4-d ... if at a live site the operand is an analysis": which operations are meant is spread over E3-d and
    E4-d. Not used.
17. E3-a wants `declarations` as "ordered declaration pairs for repeats"; E4-a admits an object or a list. B8 uses the object.
    The form isn't echoed in the record, so nothing depends on it, but no page says that outright: one sees it only from
    MEMBERS having no such member.
18. The seven operations count as `prim` with `route` = the row's name, the three old ones with `natural-add` etc.; and in
    `symbolic_deficit` `price_row` is `add`/`sub` for the old ones, the full row name for the new. Clear but irregular.

## C. Unambiguous, but hard to find or to understand

19. `attempted_debit` is `null` and `debit_attempted` false for a refused event. The names suggest the opposite (a debit was
    attempted and failed). Only the "Value" column saves the reader. B1, B2, B4 to B8.
20. `deficits` at a stop at `hold` is [0,0] (B6), at `before-quote` `null`. The first stands only in MEMBERS, not in E4-b's list,
    which speaks of "a refused event".
21. `latest_debit` on a refused event is the debit of the previous Commit: [1,0] in B1, B2, B4 to B7, and [37,1] in B8.
22. `holds_reached` for work-only and paired rows: "`[w,0]` if WorkHold was reached, then `[w,c]` if FullHold was reached".
    So a read has [[1,0]] from FullHold although the pair looks like a WorkHold's.
23. The site and `paid_event` of the entry: `d.entry` stands in the row for `occurrence`; its activation is `null` in the
    line but 1 in every `paid_event`. The two halves stand in different tables.
24. Checks of the unsized rows: that entry, read and call have a WorkCheck and no WorkHold is found only through
    "every other row that has events" in E4-b's phase table.
25. For linked-exact the selection of B7 is `d.b`, not the last event: `selected_debit` [1,0] and `available` [97,2] "right
    after the selected event's Commit". It happens that nothing is paid afterwards, so B7 doesn't tell this reading from
    "what is left at the end".
26. `bound_at_prefix` of a rule variable: "commits when the rule was tried, the call's included" gives 3 in B8. E3-h says it is
    "the ordinal of the call's Commit". Same number; two wordings.
27. `binder` `f.r1.v`: the r and number are the rule, but B8 has sites named `r` and `r2`; site `f.r2` is the body of rule 1.
    E3-a warns of this under Binders; MEMBERS' "definition, `.r`, rule from 0, a dot, the variable" is precise.
28. `rejected` of rule 0 in B8: `payload_depth` 0, `expected` and `observed` as [choice, count, alternative]. The order differs
    from the pattern's written ["con", name, number, ...]. Said clearly, easily overlooked.
29. In `shr` the letters l and u hang on b, and "near" on bits(a), the width of a width. The page explains `bits(a)` only
    after the table.
30. `["natural",5,"10111"]` in B2 is lowest digit first (29), while `binary_digits` in records is highest first. Both are said,
    MEMBERS even warns. The digit order doesn't matter for B2's bytes, since the refusal reads the width alone.

## D. Contradictions found

None that forces a different byte for these starts. The nearest to one is item 1 (E3's exception against E4's "the seven do so
too"), and there MEMBERS speaks expressly. E4-a says that this page holds before MEMBERS if they differ, and to report it.
