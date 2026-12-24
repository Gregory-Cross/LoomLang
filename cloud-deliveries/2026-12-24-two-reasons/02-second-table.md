# Which reason to end a run wins, by the page alone

Read: EDITION.md (ED), MEMBERS.md (MEM), DIVISION-PRICE.md (DIV), E3-EDITION.md (E3), and both descriptors (`contract` entries = CON n). Nothing else was opened and nothing was run. «…» is an exact quotation.

**Short answer.** For the reasons inside the language I found no pair without a winner. Every meeting follows one line of time:

operand's own end → *before-quote* stop → work (certified or not) → construction → *hold* stop → [PositionCheck, Stage] → Commit → *commit* stop → rule choice / next structural line / next event / result.

The doubts are all about limits of a compiled build (D1–D4), or about places where the sentence is there only by implication (D5–D8).

Marks: **P** decided plainly · **I** by implication · **F** the page says itself that the order is free · **U** undecided, or two sentences differ.

## 1. Table

### 1a. A scheduled stop against the checks

| # | Pair | Kinds of event | Winner | Record | Deciding sentence | |
|---|---|---|---|---|---|---|
| 1 | before-quote + too little work, construction or both | all | the stop | `fragments` `[]`, `phase` HostStop, `requested`, `deficits`, `attempted_debit` `null`, no `primitive`, no price. `settled` = `balances_before`. Projection has the cause | «the operands are obtained \| no phase is reached, so `fragments` is `[]`» (ED E4-e) with «*Before the quote* is the instant when all operands are obtained and nothing has been quoted.» (ED E4-b). No sentence names this pair: D6 | I |
| 2 | before-quote + certified stop | `shl`, x > 0 | the stop | as 1, no certificate | as 1; the certified stop has «The phases are Quote and WorkCheck» (ED E4-b) | I |
| 3 | before-quote + wrong kind | prim, length, get | the stop | as 1. The kind and row are nowhere; `source.operands` is complete | as 1; «Also there if the event is refused or interrupted» (MEM source) | P |
| 4 | hold + too little work | all | refusal for work | ends with WorkCheck or PairCheck, no hold. The schedule shows only in `start_context` | «If the event is refused before the chosen `hold` or `commit`, the refusal ends the run and the schedule has no effect.» (ED E4-e) | P |
| 5 | hold + too little construction | sized, `shr` far included | refusal for construction | … WorkHold, SizePass (not for far), ConstructionCheck, Release of `[w,0]`; `requested` `[w,c]`, `deficits` `[0,c−C]`. The WorkHold isn't the boundary `hold` | as 4, and «after FullHold» (ED E4-e, row `hold`) | P |
| 6 | hold + too little construction | paired: tuple (also empty), case, `length.tuple`, natural compare, `divmod.zero`, `divmod.short`, `shl.zero` | refusal | Quote, PairCheck; axis construction | as 4 | P |
| 7 | hold + too little of both (triple) | sized, paired | refusal for **work** | sized: `[w,s or null]`, `[w−W,d or null]`; paired: both numbers in both pairs | as 4, and «If both hold, it is refused for work.» (ED E4-b) | P |
| 8 | hold or commit + certified stop | `shl` | the certified stop | as 13 | as 4. It is a refusal by «The phases are Quote and WorkCheck, as for each refusal for work.» (ED E4-b) | P |
| 9 | hold + wrong kind | prim, length, get | both apply | Quote, WorkCheck, FullHold, HostStop, Release `[w,0]`; `primitive` all `"unreached"`, also for `add`/`sub` | «the phases up to FullHold, then HostStop, then Release of the full pair. No Stage, no Commit» (ED E4-e); «`add.natural` and `sub.natural` keep their route at a stop at `hold` that the schedule ordered» (MEM primitive) | P |
| 10 | hold + index outside (or inside) | get | the stop | **no PositionCheck**. So inside and outside give equal lines but for the operands | as 9; «have PositionCheck between FullHold and Stage» (ED E4-b) | P |
| 11 | commit + any refusal of the same event | all | the refusal | as without a schedule | as 4 | P |
| 12 | commit + wrong kind, or index outside | prim, length, get | both apply | whole paid event with the none; `stop` beside `commit` | «the whole paid event, with `stop` beside `commit` in `terminal`. The names are taken and the pair is paid» (ED E4-e) | P |

### 1b. The checks among themselves

| # | Pair | Kinds of event | Winner | Record | Deciding sentence | |
|---|---|---|---|---|---|---|
| 13 | certified + too little (or enough) construction | `shl`, x > 0 | work | `requested` `[null,null]`, `deficits` `[null,d]`; d = 0 only if C ≥ a+u, else `null` | «It stops for work with the proof w > 2^(b−1) > W.» and «`minimum` and `exact_deficit` are 0, `classification` is `sufficient`, and `deficits` is [`null`,0]» (ED E4-b) | P |
| 14 | certified + x = 0 | `shl` | row `shl.zero`, paired; it can still be refused in the ordinary way | PairCheck, numbers | «If it is 0, the row is `shl.zero`, whatever the amount and W are.» (ED E4-b) | P |
| 15 | certified + wrong kind | `shl` | wrong kind, work only | `[w,0]`, price of a wrong kind | «With two numbers the left operand of `shl` is classified by its own width» and «If x > 0 and b ≥ bits(W) + 2» (ED E4-b): both need numbers | I |
| 16 | work + construction | sized | work | `size_pass` unreached, S and D. `requested` and `deficits` can differ in having `null` (S two numbers, D = {0}: `[w,null]`, `[w−W,0]`) | «If both hold, it is refused for work.»; «So one can be `null` and the other not.» (ED E4-b) | P |
| 17 | work + construction | paired | work | PairCheck with both truths false, `deficits` both positive, axis work | «for a paired row [max(0,w−W), max(0,c−C)]» (ED E4-b); «tested by itself: it can be `true` when the work fails» (MEM PairCheck) | P |
| 18 | work + construction | entry, reads, calls, get, every wrong kind | only work can fail | `deficits` `[w−W,0]` | «can't occur, c = 0» (ED E4-b, phases) | P |
| 19 | too little work + wrong kind | prim, length, get | wrong kind picks the row, then the refusal | `requested` `[w,0]`, no `width_evidence`, `primitive` unreached | «For a wrong kind, w = h(x) + h(y) + 1.» (ED E4-b); «WorkCheck, passed, and refused for a row that is not sized» (MEM) | P |
| 20 | too little work + index outside | get | the refusal | the line doesn't say whether the index was inside; the price is equal | «For get, fund the common request before deciding the position.» (E3-b) | P |
| 21 | wrong kind + divisor 0 | divmod | wrong kind | the admitted none, no number taken | «This holds for `divmod` also if the divisor is 0.» (ED E4-b) | P |
| 22 | wrong kind + index outside, or empty tuple | get | wrong kind if the subject is no tuple or the index no number; else outside | no PositionCheck for the wrong kind | «Retain none without a position test.» (E3-b get.wrong-kind) | P |
| 23 | C = 0, work enough | sized | construction, after the size pass | SizePass shown (not for far) | «A size pass that is reached runs also if C = 0.» (ED E4-b) | P |

### 1c. Calls, operands, next event, end of the run

| # | Pair | Kinds of event | Winner | Record | Deciding sentence | |
|---|---|---|---|---|---|---|
| 24 | too little work + no rule fits (or one fits) | ruled call | the refusal | event line, `rule-selection` with `unreached`/`WorkCheck`, then the cuts, then the projection with the axis | «Only the `rule-selection` line of a call refused for work stands before them.» (ED E4-e) | P |
| 25 | before-quote or hold + no rule fits | ruled call | the stop | no `rule-selection`; cuts; cause | «A ruled call interrupted at any of these boundaries gives no matcher line.» (E3-e) | P |
| 26 | commit + no rule fits (or one fits) | ruled call | the stop | call paid, activation taken, no `rule-selection`, **no `failure`**, cuts are written | «A call that is interrupted by the schedule has no such line, not even after its Commit.» (MEM lines); «The public interrupted projection has only cause within stop, no result or failure, and no value accesses.» (E3-e) | P |
| 27 | no rule fits + open analyses | ruled call | the failure | `rule-selection` `unmatched`, no cut, though an enter stays without a select | «A call that no rule matches is no stop: such a run has none of these lines.» (MEM lines) | P |
| 28 | an operand's stop, refusal or failure + any reason at the enclosing event | all with children | the operand's | no line, no visit, no schedule effect for the enclosing event | «A child stop suppresses later arguments and the enclosing quote.» (E3-b); «If an operand ends in a stop or in an unmatched call, the operation isn't reached.» (ED E4-b); «A visit that never comes has none either.» (ED E4-e) | P |
| 29 | left operand of a wrong kind + the right one ends | prim, get | the right one's end | the left stands in `completed` of the frame | «Evaluate both operands left to right before dispatch. Preserve an earlier child terminal.» (CON 52) | P |
| 30 | commit + refusal, guard or stop at the next event | all | the stop | next event has no line | «After the line of the stopped event come the `analysis-subject-cut` lines of the open analyses, then the projection.» (ED E4-e) | P |
| 31 | commit + a structural line due next (`let-extension`, `analysis-enter`, `analysis-select`) | all | the stop | the line due isn't written | as 30; «Interrupt before normal drops or transfer.» (E3-e) | P |
| 32 | commit + open analysis whose subject this Commit gave | all | the stop | that analysis gets a cut, no select | «An analysis whose subject was supplied by the very Commit at which the run is stopped is one of them.» (MEM lines) | P |
| 33 | commit + normal end | last event | the stop | `stop` with the cause, no `result`, accesses `[]`, exit 0. An answer too long to print does no harm | as 26, second sentence; «At Commit keep the published record, sample and debit with no hold, skip the continuation.» (CON 94). The last event is never named: D5 | I |
| 34 | before-quote or hold, or a refusal + normal end | last event | stop or refusal | as elsewhere | rows 1–7 | P |
| 35 | before-quote at the first event of a body + the line that opens the body | first event of a let body, branch or rule | no contest | the structural line comes first, then the stopped event | «`let-extension` after the initializer and before the body» and its neighbours (MEM lines) | P |
| 36 | three names of a division + commit | `divmod.short`, `divmod.funded` | the stop, after all three | k, k+1, k+2 are taken | «No stop is possible between them.» (ED E4-c) | P |
| 37 | any refusal or stop + several open analyses | all | – | one cut each, innermost first, all with the same `stop` | «one `analysis-subject-cut` for each analysis entered but not yet selected, innermost first» (MEM lines) | P |

### 1d. Limits of a build

| # | Pair | Kinds of event | Winner | Record | Deciding sentence | |
|---|---|---|---|---|---|---|
| 38 | length of a result + any refusal, before-quote, hold | rows that form numbers | refusal or stop | whole record, exit 0 | «A limit on the length of a result comes after every refusal and after a stop before the quote or at `hold` of the same event, and before a stop at its `commit`.» (ED E4-e) | P |
| 39 | length of a result + commit, or + last event | same | the limit | no line for the event, incomplete | as 38; for the last event «it writes neither the line that it can't make nor any later one» (ED E4-e) | P |
| 40 | no workspace + construction refusal, or hold (+ length: triple) | `mul`, `divmod.funded` | either | whole record or incomplete | «So this can come before a refusal for construction and before a stop at `hold` of the same event.»; «Room for kept digits is workspace, also if the result would have been too long.» (ED E4-e) | F |
| 41 | no workspace + before-quote, work refusal, certified stop | same | stop or refusal | whole | «A build may ask for this room after the WorkHold, when c isn't known yet.» (ED E4-e) | I |
| 42 | height of price, time, number of events, length of a record + anything | all | either | right beginning, then nothing; exit not 0 | «For any other limit no order is fixed.» (ED E4-e) | F |
| 43 | height of price + certified stop | `shl` | the certified stop, since no price is formed | whole | «the quote forms neither 2^b nor w» (ED E4-b), against row 42's sentence | I |
| 44 | `memory guard` + any refusal, or before-quote | all | refusal or stop | whole | the guard's line stands in place of that «of an event that has reached its FullHold» (ED E4-e) | I |
| 45 | `memory guard` + ordered hold | all | either, or the ordered stop | see D1 | row 42's sentence against CON 50 (stop line prepared before the hold) | U |
| 46 | `memory guard` + commit, or + index outside, or + last event | all | the guard | the form of a stop at `hold`: `after` hold, no PositionCheck, `route` unreached | «in the form of a stop at `hold` with the cause `stack guard` or `memory guard`» (ED E4-e) | P |
| 47 | `stack guard` + ordered before-quote or hold | call | ordered stop, or either | see D1 | «WorkCheck, hold, scheduled stop if due, depth test, frame acquisition» (CON 114) against row 42's sentence | U |
| 48 | `stack guard` + too little work | call | the refusal | whole | «the stack guard fires only at a funded ordinary call» (CON 114); the guard's FullHold would need `unreserved` `[W−1,C]` with W = 0. But see D1 | I |
| 49 | `stack guard` + no rule fits, or + commit | ruled call; any call | the guard | in place of the call's line; no `rule-selection`; then cuts and projection | CON 114's order (depth test before Commit), and row 24's sentence | I |
| 50 | lack of storage for the stop line + ordered hold | formations, prim, get, length | the lack of storage | no line | «Storage failure releases that hold once, sends no event» (E3-b) | P |
| 51 | ordered hold with the cause `memory guard`/`stack guard` + the same real limit | all | judged as the ordered stop | see D2 for `add`, `sub` | «A stop ordered by the schedule at that visit and boundary with that cause is judged as the ordered stop.» (ED E4-e) | P, with a trap |

### 1e. Observers

Both observers run separately and the winner is the same. `ordinary` shows neither debit nor rest. `linked-exact` adds two members by «what was left right after the selected event's Commit; if it never committed, what is left at the end» (MEM projection):

- the selected event is stopped at `commit`: its own debit, and the rest just after it;
- it is refused, stopped before the quote or at `hold`, or never reached: `[0,0]` and the final rest, after the release;
- it committed before another event ended the run: its own sample stays;
- it is an unmatched call: it did commit, so `[1,0]` and the rest after it.

All **P**. For a guard's stop the second line follows from its form (**I**).

## 2. Doubts, the most serious first

### D1 · Guard of the build against an ordered stop or a refusal at the same call (undecided)

- ED E4-e: «For any other limit no order is fixed.»
- CON 114, which holds «where this page says nothing else» (ED E4-a): «With provisional D=64 the stack guard fires only at a funded ordinary call at caller depth D. Order (A1 646) is WorkCheck, hold, scheduled stop if due, depth test, frame acquisition.»
- ED E4-e lets the guard stand «in place of the line of that call, or of an event that has reached its FullHold». Read closely, the condition on FullHold belongs to the event of a memory guard and not to «that call».

Is "no order is fixed" something else than CON 114, so that it cancels the order there? The page doesn't say.

*Smallest start.* `d(p) = tuple[call d(p)]`, a compiled program with 64 open calls. The 64th call of `d.c` is the one at the bound; before it 1 + 64 + 63 = 128 work is paid.
(a) W = 129, schedule `{"selection":["d","c",64],"after":"hold","cause":"x"}`.
(b) W = 128, no schedule: that call has W = 0.

*Reading 1* (CON 114): (a) the ordered stop with cause `x`, (b) the refusal for work. Both are whole answers, and a guard there is a **difference**.
*Reading 2* (ED E4-e): the program may write `stack guard` in (a), and may be incomplete in (b). The run is only **incomplete**. In (b) a guard line can't be written in the given form (`unreserved` would be −1), so there reading 2 is weak.

The same for `memory guard` against an ordered `hold`: CON 50 has the stop line ready before the full hold, so an ordered stop needs no more storage; but no sentence says that it goes first.

*Mended.* "At a call, `stack guard` comes after a refusal for work and after an ordered stop before the quote or at `hold`, and before the Commit. `memory guard` comes only after the FullHold, and after an ordered stop at `hold` of the same event. For any limit not named here no order is fixed."
(If the freedom is wanted: "…; this holds in place of the order in contract 114.")

### D2 · Ordered `hold` with the cause `memory guard`, on a natural `add` or `sub` (decided, but a lawful build is called wrong)

- ED E4-e: the build's own stop has «`"unreached"` as `route` also for `add` and `sub`».
- ED E4-e: «A stop ordered by the schedule at that visit and boundary with that cause is judged as the ordered stop.» The expected line then has the route `natural-add`.

*Smallest start.* `d(p) = add[p,p]`, W = 100, C = 10, schedule hold at `d.n` 1 with cause `memory guard`; the build really lacks storage there.
*Reading 1:* the line with `unreached` is judged as the ordered stop, so it is a **difference**. *Reading 2:* the route shows that it is the build's own, so it is **incomplete**.
The sentence favours reading 1. With D1 mended the case can't arise.
*Mended* (if D1 stays open): "… is judged as the ordered stop. For `add.natural` and `sub.natural` the route tells the two apart, and a line with `unreached` is the build's own stop."

### D3 · A line too long for a build: silent limit, or `memory guard`? (undecided which; both runs are incomplete)

- ED E4-e: «How long a number, how high a price and how long a record may be is the choice of the build», and at such a limit «it writes neither the line that it can't make nor any later one».
- ED E4-e, the exception: «a lack of storage for the line of an event. Then it writes a stop of its own».

A program with a fixed line buffer meets both descriptions at once.
*Smallest start.* `d(p) = mul[p,p]`, p with so many digits that only the paid line is longer than the buffer.
*Reading 1:* nothing for this event, exit neither 0 nor 2. *Reading 2:* a `memory guard` line, cuts, projection, any exit. The judge can't see the reason, so it can't enforce either.
*Mended.* "A compiled program whose storage for a line is too small, whether by its own fixed size or because none is left, may write `memory guard` or break off. A limit on the length of a number or on the height of a price is never told as `memory guard`."

### D4 · Listing sentences that forget the build's own stop (settled elsewhere)

- MEM private-event: «An event *commits*, is *refused* by a check (E4-b), or is *stopped* by the schedule of the start (E4-e).» The guard is a fourth way.
- MEM stop, `after`: «of the schedule: `before-quote`, `hold` or `commit`». With a schedule `commit` at the event where a guard strikes, this literally gives `commit`; without a schedule it gives nothing.
- MEM lines: «A call that is interrupted by the schedule has no such line». Not said for a ruled call stopped by a guard.
- MEM projection: «The last line of every run that entered.» Untrue of an incomplete run; ED's *Words* say the same of the projection.
- ED E4-e: «**Exit:** 0 for every run that has a projection» against «A build that can still choose it takes neither 0 nor 2.» for a run that ends by a guard.

*Smallest start for `after`.* `d(p) = tuple[]`, schedule `commit` at `d.n` 1, no storage for the paid line. *Reading 1:* `after` `commit`. *Reading 2:* `hold`.
Settled for reading 2 by «in the form of a stop at `hold`»; the missing `rule-selection` line by row 24's sentence; the exit by «Such a run is incomplete too, whatever its exit».
*Mended.* In MEM: "`after`: of the schedule; `hold` for a stop of the build." "… or is stopped, by the schedule or by the build itself (E4-e)." "A call that is interrupted, by the schedule or by the build, has no such line." "The last line of every run that entered and is not cut short by a limit." In ED: "Exit: 0 …; for a stop of the build any exit is allowed."

### D5 · Stop at `commit` of the last event, or of a call that no rule fits (implied, settled)

The table of E4-e says only «the whole paid event, with `stop` beside `commit` in `terminal`». It doesn't say that the finished value is not shown.
*Smallest start.* `d(p) = p`, schedule `commit` at `d.n` 1.
*Reading 1:* projection `{"stop":{"cause":…}}`. *Reading 2:* nothing was left to stop, so `result` is shown.
Settled for 1 by E3-e: «The public interrupted projection has only cause within stop, no result or failure, and no value accesses.»
*Mended* (E4-e, row `commit`): "… The run ends here, also if this was its last event or a call that no rule fits: the projection has the cause and neither `result` nor `failure`."

### D6 · Stop before the quote against a refusal (implied, settled)

The deciding sentence lists two boundaries only: «If the event is refused before the chosen `hold` or `commit`, the refusal ends the run».
*Smallest start.* `d(p) = p`, W = 0, schedule `before-quote` at `d.entry` 1.
*Reading 1:* HostStop, `fragments` `[]`. *Reading 2:* refused for work, since w > W holds anyway.
Settled for 1 by «no phase is reached».
*Mended.* Add: "A stop before the quote comes before every refusal of its event, the certified one too."

### D7 · Contributions of a tuple or case stopped before its quote (two sentences, settled)

- CON 92: «A formation instead retains the completed contribution reads even when no quote follows.»
- MEM: «The event itself is never among them, not even when it is stopped before its quote.», and `fragments` is `[]`. So the reads have no place in the line.

*Smallest start.* `d(p) = tuple[p]`, `before-quote` at the tuple. *Reading 1:* the reads appear nowhere. *Reading 2:* the tuple's own frame stays in `pending_construction` with one read.
Settled for 1: ED puts E4's files before E3's, and «The same order and the same rules hold for `pending_construction` and `pending_primitives`.» For the frames *around* the event the reads do stay.
*Mended* (MEM `pending_construction`): "A tuple or case stopped before its own quote shows its contributions nowhere."

### D8 · Price limit at a certified `shl` (implied; small)

«For any other limit no order is fixed.» would let a build plead its price limit at any event, also where «the quote forms neither 2^b nor w».
*Smallest start.* 1 shifted left by 2^80 with W = 200. *Reading 1:* the certified stop is due, since no price is formed that could be too high. *Reading 2:* the build may be incomplete.
I read 1.
*Mended.* "A certified stop meets no limit on the height of a price."

## 3. Looked for and found in order

- The two meanings of *hold*: WorkHold is never the boundary, by «after FullHold».
- `requested` in the Quote against `requested` in the line, for all kinds of row and all endings: ED E4-b and MEM agree.
- `deficits`: ED E4-b, ED E4-e and MEM together cover refusal, certified stop, before-quote, hold and commit, without a gap.
- The certified stop at each size of C, the exact limits included: one record each.
- `shr` far: no SizePass at a refusal for construction, at `hold` and at a Commit alike.
- "The schedule has no effect" isn't meant for `start_context.schedule`, which is always «of the context».
- A visit counts also when it is stopped before the quote (E3, head), so the visit number of a stop is clear also where a site is reached inside its own operands.
