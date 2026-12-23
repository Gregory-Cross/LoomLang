# Doubts of the blind reader (starts A1 to A8)

Sources used: only the files of `blindA`. Nothing else was opened. The SHA-256 of E3, MEMBERS, DIVISION and the descriptor equal those in the table of E4-a.
Every line comes from hand-decided events. `helper/` formats, adds up the balances and holds no program evaluator. As a test of the format, it reproduces the division line of E4-i byte for byte; the refused shift of A3 has the same nesting of members as the second example.

No start forced a blind guess. Below, "bytes" says what would change under the other reading.

## Places with two readings, or that rest on putting several sentences together

1. **Own frame at a stop before the quote (A8, line 5).** E3-e: "For "before-quote" omit scheduled_stage, keep pending frames". E3-b closes the child frame "when both return", and the MEMBERS table says of `pending_primitives` only "the operations, `length` and `get` whose operands are being evaluated". Is the stopped inner `or` still a pending primitive? I chose no: only the outer `or` is listed. Reason: MEMBERS under `pending_arguments`, "The event itself is never among them", plus "The same order and the same rules hold for `pending_construction` and `pending_primitives`". The deciding words stand under another member, and are about calls there. Bytes: `pending_primitives` of A8 line 5.

2. **`pending_loops: []` and forced `pending_primitives` (A8, line 5).** "`pending_loops` | the run stops before the quote | `[]`" stands in MEMBERS alone. E4-e lists what is special at such a stop ("`fragments` is `[]`. The member `phase` is `HostStop` ... There is no `primitive`") and doesn't name it; a reader who trusts that list as complete loses the member. MEMBERS is unambiguous. Bytes: that member.

3. **The committed stop: is there a HostStop fragment? (A7, line 4).** E4-e: "the whole paid event, with `stop` beside `commit` in `terminal`", while `stop.phase` is "HostStop" and the member `phase` is "Commit". I wrote no HostStop fragment. E3-e agrees: "add only the sibling terminal.stop". In E4 it follows only from the wording "whole paid event" and from the title "HostStop, at the stop `hold`" in MEMBERS. Bytes: `fragments`, `phase`.

4. **The sample of a run stopped at its Commit (A7, last line).** `available` is "what was left right after the selected event's Commit; if it never committed, what is left at the end". Both parts give [42,3] here. `selected_debit` is [55,6], as the event committed though it was stopped. No real doubt.

5. **`minimum`, `deficits` and D of the certified stop (A3, line 5).** "`minimum` is the point of D if there is one" gives 0. "If only the point becomes 0, they stay two" keeps the kind `point-interval`. The rule in the general list ("d is the number of D, below, if D has only one, else `null`") gives `deficits` [null,null]. All agree, but the certified case is spread over five places: the bullets on `deficits` and `requested`, the bullets on D, the certified paragraph, and MEMBERS. The second example of E4-i was what made me sure. Bytes: `width_evidence`, `deficits`.

6. **The order of `minus` in S and D (A3, line 5).** "Else it is the same object with `minus` greater by C, so C for the lower and C+1 for the upper end." With C = 8: 8 and 9. C is what is left at the event, not the grant; here both are 8, so the start doesn't separate them. W does: left 5, grant 9. `available` is 5 by the paragraph Words ("not the grant").

7. **A far `shr` without construction (A4, line 4).** Three sentences meet: "An event is refused for construction if c > C"; E3-b "measure exact c read-only even at C=0"; and the far row has no SizePass. I wrote Quote, WorkCheck, WorkHold, ConstructionCheck, Release; Quote `requested` [24,null] although the same Quote shows `header_size.construction` 1; event `requested` [24,1], `deficits` [0,1]. That a number shown in the Quote is `null` in the Quote's `requested` looks odd, and is said outright ("also for `shr.natural` far"). Unambiguous. Bytes: `fragments`.

8. **p of `divmod.zero` (A2, line 6).** "bits(2(a+b+2)), shown but not used", and MEMBERS "also `divmod.zero`". So `p` 4 is there, while `K` and `L` are not. That K and L are absent stands in MEMBERS alone; E4-b says "For a division by a positive number let ... L is only shown in the record". Bytes: `e4_price`.

9. **The first slot of ⟨0,x⟩ (A2, line 6).** The divisor is a formed zero `["formed",1]`, the pool has no zero. The slot is `["canonical","natural-zero"]`, and `canonical_zero` stays out of `start_context`. The text says both. But the `source` text `descriptor-canonical-zero` suggests that the *descriptor* provides it, which reads against "depends on the pool alone". Bytes: `slots`, `slot_origins`; `start_context` of the whole record.

10. **The admitted none of A5.** A literal `l` that hasn't been read yet at the time of the `and` already makes the pool's `o` the admitted none ("is the literal of any site"). So the wrong kind returns `"o"` and not `["builtin","none"]`. E3-c says "Reuse equal rooted constants first", the same thing in harder words. If the reader took "uses" as "has used so far", the name would be wrong in lines 4 to 7. The sentence excludes that, though without saying "also before it is read".

11. **Emission ranges of a product by 0 (A1, line 6).** Size pass: x 0..2 and the zero 0..0. Emission: "operand 1, 0 to min(a,c)−1", so x 0..0. The next sentence, "That is the whole width unless a factor is 0", confirms it. For `sub` (line 5) the emission is "the same" as the size pass, so 0..2 although c = 1. The two rules treat the same situation (short result) differently; I followed the table. Bytes: `digit_ranges` in Stage and in `publication`.

12. **Three spellings of one old row (A1 line 5, A2 line 5).** The row is `sub.natural` in the tables, `natural-sub` in `primitive.route`, `sub` in `price_row`; the price member is `natural_sub_price` and has no `route`. For the seven it is always the row's name. All is stated in MEMBERS, but it invites a mistake.

## E4 against E3

13. E3-h and the table of E3-e are replaced as a whole, yet the prose of E3-e stays in force and goes on using what they defined ("Append exactly the HostStop and Release fragments of REF 3812–3816"). REF isn't available to a reader of these files. For my starts MEMBERS covered each such place.

14. E3-b: "p=bits(2(a+b+2))" is defined for the whole of E3-b; for the shifts E4 has another p. The price table and MEMBERS ("the shifts have their own") settle it. Bytes for A4: p = bits(8) = 4, T = 16, w = 24. With E3's p = bits(16) = 5 w would be 28.

15. E3-a "Reject ... divmod" against E4's operation `divmod`: resolved by the change table. No bytes.

16. E3-b: "Every formation has fresh backing" and "Preflight counts, destinations and tickets" are about storage, and stand among rules on what the record shows. It took a while to see that no byte depends on them.

17. E3-e: "The Quote fragment ... writes [w,null]. ... The four sentences after it hold for every sized row too". To apply this I had to count sentences in E3-e. E4-b repeats their content in full, so the counting is needless.

## Hard to find, though unambiguous

- "Table E4-b" is the name of the price table and of the table of digits read, and MEMBERS points to both; the table of S has no name of its own.
- That a `get` has no `primitive` member stands only in MEMBERS (row `primitive`), as does that `length` alone shows `arity` in `operand_headers`.
- That the entry has `activation` null but Commit and `paid_event` say 1: E3-e and MEMBERS (two places).
- `deficits` is [0,0] for a paid event: MEMBERS only, in E4; the bullet in E4-b speaks of refused events.
- `holds_reached` for a paired or work-only row holds only [w,c]: it follows from "if WorkHold was reached".
- Whether an operand header shows the zero mark: E4 calls it part of the header of a value, and "What a quote may use" is "the headers". The record's `operand_headers` has no such member; one learns this only by its absence in MEMBERS.
- "A sized row", "sized by its headers", and "Below, *sized* includes the far row": the word changes its extent in the middle of E4-b.

## Hard to understand, though unambiguous

- "D is its image under s ↦ max(0, s−C)" with "D has the kind of S, with one exception: if the point and the lower end ... both become 0". The exception is clear only on a second reading.
- "from min(t,v)−1 down to c−1 ... none if min(t,v) < c" (`and`, `or`, `xor`): needs an example. No start here reaches a paid one.
- E3 throughout: telegraphic sentences such as "Bind by resolved identity thereafter" or "Apply B08 below". For these starts I needed E3-a (syntax), E3-b (prices of old rows, `get`), E3-c (names) and E3-e.

## Doubts that didn't matter for these starts

- The angle brackets of a tuple's text are never named by code point. I copied them from MEMBERS (U+27E8, U+27E9). Bytes: result of A5.
- E4-e: a limit on the length of a result comes "before a stop at its `commit`", the missing buffer "before a stop at `hold`". Whether a limit on the length of the *record* has a place in this order isn't said.
- "No comparison counts an incomplete run": an incomplete run may already have printed lines that differ; whether this difference counts isn't said clearly.
- E4-e, `hold`: `holds_reached` for a far `shr` at `hold`, and `primitive.route`, "unreached" for the seven but kept for `add` and `sub`: stated, but an exception without a reason.
- A `selection` of the linked-exact observer on a visit that is never reached: covered by "`[0,0]` if it never committed".
- The three open answers (Q1 to Q3) were taken as yes. Q1 matters for A6: γ = 5, w = 37, deficit 15. Q2 matters for A7: names 1, 2, 3 for quotient, remainder, tuple. Q3 matters for none.
