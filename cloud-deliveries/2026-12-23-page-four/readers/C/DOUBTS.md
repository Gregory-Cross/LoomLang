# Doubts, gravest first

None of them touched starts 21 to 24.

**1. E4-a, Values of these members: the zero.**
"s is one text of w binary digits, the lowest first, and the highest is 1 unless the number is 0"
- Reading A: `["natural",3,"000"]` is a legal 0 (three digits, highest not 1, but the number is 0).
- Reading B: 0 is only `["natural",1,"0"]`, as E3-a has it ("high digit one except single zero").
- This decides exit 0 or 2, and E4 holds before E3.
- Repair: "... and the highest is 1; the number 0 is only `["natural",1,"0"]`."

**2. E4-e: a buffer that doesn't fit, against a refusal of the same division.**
"A limit on the length of a result comes after every refusal and after a stop before the quote or at `hold` of the same event" beside "An image asks for them after the WorkHold, when c isn't known yet. If there is no room, the hold is released and the run is incomplete".
- Reading A: a division with c > C, or with a stop at `hold`, still gives its refusal or stop, whatever the build's limits.
- Reading B: the buffer comes before the size pass, so the same division is incomplete.
- Repair, after the Q3 sentence: "So this comes before a refusal for construction and before a stop at `hold`; the order given above is for the length of a result alone."

**3. E4-e: a limit that is met at no event.**
"A run that meets one is *incomplete*: it writes no line for the event at which it stands, no further line and no projection. It says outside the record which limit it met, at which site and visit."
- "How long a record may be" is one of these limits. It can be met in the projection (E3-e, Size of the answer), in a `private-structure` line, or in a pool number before the entry. Then there is no event, site or visit to name.
- Reading A: such a run takes back or omits the line of the last event. Reading B: that line, already paid, stays, and only the line that doesn't fit is missing.
- Repair: "It writes neither the line that it can't finish nor any later one. It names the limit, and the site and visit if it stands at an event."

**4. E4-g: a refusal without an exit.**
"A build that lacks one of the 41 rows refuses each program that asks for it, before the run and without a line."
- "it" can be the row (only programs that use that operation) or the profile a4-pair. E4-a says that a4-pair "never lacks a row", and E3-a rejects an absent row at the binding check, which favours the whole profile.
- The exit isn't given: 2, as for a document error, or something neither 0 nor 2, as for an incomplete run.
- Repair: "... refuses each start of a4-pair [or: each program with an operation that needs the row] with exit N ...".

**5. E4, Words: words that E3's page doesn't explain.**
"This page uses the words of E3's page: *site*, *visit*, *activation*, *binder*, *handle*, *pool*, *offered*."
- E3's page defines site, visit and activation. It uses handle, pool and offered without saying what they are. The explanations are in PROGRAM-INPUT.md, which E4 admits "only" for the byte of a refusal.
- *observer*, *grant*, *projection*, *selection* and *live* are used too and aren't listed.
- Repair: one line, "The *pool* is the map of the start's values, a *handle* a name that `admissions` maps to a value, the *offered* one is the entry's argument, a *binder* a name that a local reads, the *grant* the two starting allowances, an *observer* one of `ordinary` and `linked-exact`, the *projection* the last line."

**6. E4-b: the step schedules other than that of a division.**
"γ counts the steps of the step schedule" and "the step schedule reads every digit from the first to the last, both included, in this direction."
- Only a division has a written schedule (DIVISION, section 1). For `mul`, 2(ab+R) steps, nothing says what a step is, and for shifts and bitwise operations only an INFERENCE does that "adds no rule".
- Reading A: there is a schedule somewhere that a build must be able to show. Reading B: the price and the ranges are the whole rule.
- Repair: "Only the schedule of a division is written out. For the other rows γ and the ranges of the table are the rule."

**7. E4-e, table, `before-quote`.**
"the event's line has no phase; its `phase` is HostStop"
- Read alone it contradicts itself: is the member `phase` missing or there? MEMBERS shows that it is there.
- Repair: "no phase was reached, so `fragments` is `[]`; the member `phase` is `HostStop`, and ...". The row also leaves out that `pending_primitives` and `pending_loops` are then always there. "Members: see MEMBERS" would do.

**8. E4-a, the change to E3-b.**
"all nine sized rows of E4-b do" (measure after work funding)
- E4-b: "Below, *sized* includes the far row of `shr.natural`", and that one has no SizePass and doesn't measure. The nine rows are nine only if `shr.natural` counts once, and then half of it doesn't measure.
- Repair: "the nine sized rows of E4-b do, but `shr.natural` far takes c from the headers."

**9. E4, Words: "A *document error* and a *ground* both keep a start from its entry."**
- The screen of B14 (E4-d) is a third thing that does so: exit 2, no line, after the grounds. Here it is left out, so a reader may take it for a document error, which would come before a single ground and turn exit 0 into 2. E4-d has the right order.
- Repair: add "The screen of E4-d is a third, and comes last: exit 2 and no line."

**10. E4-c, table of names.**
"A value has one name"; the row for `["canonical","natural-zero"]` is "the number zero of the pool".
- The zero in ⟨0, x⟩ has this name also without a zero in the pool. That stands only three paragraphs later.
- Repair: add to the row "and the first slot of `divmod.zero`".

**11. MEMBERS, local of a rule.**
The row `argument_paid_event` has neither a "When" nor a value, while the row above it, `argument_origin`, is limited to a bare none.
- Reading A: the two exclude each other, as `initializer_origin` and `initializer_paid_event` do. Reading B: it is always there, and for a bare none it is the payment of the subject.
- B follows from the rule "a member is there on every path unless ...", but the value for a bare none isn't said here.
- Repair: value "always; for a bare none as in `prepayment`".
