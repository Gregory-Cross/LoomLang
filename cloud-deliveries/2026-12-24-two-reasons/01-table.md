# Two reasons at one event: the table from the page alone

Made from the pages only, before any evaluator, runtime, record or test document was opened. E4 is `read/EDITION.md` of `claude/cloud-2026-12-24-last-lines-four` at 86e5a53b (SHA-256 `a34917ad…4e02d`), MEMBERS its companion, E3 the frozen page of edition 3. Unless marked otherwise each row is SOURCE (the sentence) with INFERENCE (its use for the pair).

**Reasons.** Q, H, M: a stop planned at `before-quote`, `hold`, `commit`. W: w > W. C: c > C. K: an operand of a wrong kind. U: no rule fits. X: the index is outside. Z: the certified stop of `shl`. L: a limit of the build. K and X end nothing by themselves: they choose the row. Two stops of the schedule never meet, since a start has one.

**Kinds of event.** *Work only* (c = 0): entry, literal, local, call, `length` and `get` in all their rows but `length.tuple`, every wrong kind. *Paired*: tuple, case, `length.tuple`, `compare` of two numbers, `divmod.zero`, `divmod.short`, `shl.zero`. *Sized*: `add`, `sub`, `mul`, `divmod.funded`, `shl.natural`, `shr` near, `and`, `or`, `xor`. *Far*: `shr` far, sized without a size pass.

## The sentences

- **s1** E4-b: "*Before the quote* is the instant when all operands are obtained and nothing has been quoted." With E4-e, row `before-quote`: "no phase is reached, so `fragments` is `[]`".
- **s2** E4-e: "If the event is refused before the chosen `hold` or `commit`, the refusal ends the run and the schedule has no effect."
- **s3** E4-b: "An event is refused for work if w > W, for construction if c > C. If both hold, it is refused for work."
- **s4** E4-e, row `hold`: "after FullHold | the phases up to FullHold, then HostStop, then Release of the full pair. No Stage, no Commit".
- **s5** E4-e, row `commit`: "the whole paid event, with `stop` beside `commit` in `terminal`. The names are taken and the pair is paid".
- **s6** E3-e: "The public interrupted projection has only cause within stop, no result or failure, and no value accesses."
- **s7** E3-e: "A ruled call interrupted at any of these boundaries gives no matcher line." MEMBERS: "A call that is interrupted by the schedule has no such line, not even after its Commit."
- **s8** E3-b: "For get, fund the common request before deciding the position." E4-b: "`get.inside` and `get.outside` have PositionCheck between FullHold and Stage".
- **s9** E4-b, table: wrong kind, "when an operand is a tuple or a case", c = 0; the other rows say "two numbers". "This holds for `divmod` also if the divisor is 0."
- **s10** E4-b: "If x > 0 and b ≥ bits(W) + 2 … It stops for work". "The phases are Quote and WorkCheck, as for each refusal for work." "If it is 0, the row is `shl.zero`, whatever the amount and W are."
- **s11** E3-e: "A WorkCheck refusal of a ruled call still emits unreached under B13, directly after the refused event and before the subject cuts."
- **s12** E4-e: "A limit on the length of a result comes after every refusal and after a stop before the quote or at `hold` of the same event, and before a stop at its `commit`."
- **s13** E4-e, no room for the workspace: "A build may ask for this room after the WorkHold … So this can come before a refusal for construction and before a stop at `hold` of the same event." "For any other limit no order is fixed."
- **s14** E4-b: "If an operand ends in a stop or in an unmatched call, the operation isn't reached." E3, contract 90, says so for every enclosing event.

## Pairs at one event

| Pair | Kinds | Wins | What the record shows | By |
|---|---|---|---|---|
| Q W | all | **Q** | no fragments; `requested`, `deficits`, `attempted_debit` null; phase HostStop; no line of a refusal; projection with the cause, not the axis | s1. By implication: s2 names only `hold` and `commit` |
| Q C, Q W C | paired, sized, far | **Q** | the same | s1, the same |
| H W | all | **W** | Quote and the first check; `stop` has the axis; nothing is held | s2 (s4: FullHold isn't reached) |
| H C | paired | **C** | Quote, PairCheck | s2 |
| H C | sized, far | **C** | Quote, WorkCheck, WorkHold, (SizePass), ConstructionCheck, Release of [w,0]. The WorkHold is not the `hold` of the schedule | s2 and s4: "after FullHold" |
| H W C | paired, sized, far | **W** | as W C | s2, s3 |
| M W, M C, M W C | as for H | **the refusal** | as for H. Nothing is paid, no name taken | s2, s3 |
| W C | paired | **W** | PairCheck with both truths false, both numbers in `deficits`, axis work | s3, and the list of `deficits` |
| W C | sized, far | **W** | Quote, WorkCheck with `width_evidence`; [w−W, d] | s3, and the list of `deficits` |
| W C | work only | cannot meet, also at C = 0 | c = 0 is never above C | table of phases |
| K with Q | `add` to `xor`, `length`, `get` | **Q** | as Q; which row it would have been stays unsaid but for `source` | s1 |
| K with H | the same | **H**, at the price of the wrong kind | FullHold [w,0], HostStop, Release [w,0]; `primitive` unreached, also for `add` and `sub` | s4; MEMBERS on `primitive` names only the natural rows |
| K with M | the same | **M** | paid [w,0]; the admitted none is the reference; no name is taken | s5, s9 |
| K with W | the same | **W** with w = h(x)+h(y)+1 (`length`: h+1) | WorkCheck of a row that isn't sized: no evidence of widths | s9, s3 |
| K with C | the same | no refusal | paid also at C = 0, where two numbers would be refused | s9 |
| K with divisor 0, with 0 at the left of `shl`, with a long amount | `divmod`, `shl` | **K** | the row of the wrong kind; no certificate | s9; s10 speaks of two numbers |
| Z with Q | `shl` | **Q** | as Q | s1 |
| Z with H, Z with M | `shl` | **Z** | Quote, WorkCheck with certificate | s10 and s2 |
| Z with C | `shl` | **Z**, for work | `deficits` [null, d] | s10; "In a certified stop, below, it is [`null`, d]" |
| Z with x = 0 | `shl` | **no Z**: `shl.zero` | PairCheck, and W, C, Q, H, M as for every paired row | s10 |
| X with Q | `get.outside` | **Q** | as Q | s1 |
| X with W | `get.outside` | **W** | no PositionCheck: a refused `get` doesn't tell inside from outside | s8 |
| X with H | `get.outside` | **H** | FullHold, HostStop, Release, **no PositionCheck** | s4, s8 |
| X with M | `get.outside` | **M** | PositionCheck with `in_range` false, paid, the none | s5 |
| X with K | `get` of no tuple, or by no number | **K** | no PositionCheck | E3-b: `get.wrong-kind` |
| U with Q, H | ruled call | **Q, H** | no `rule-selection` line; projection with the cause | s7, s6 |
| U with W | ruled call | **W** | one `rule-selection` line, `unreached`, before the cuts; no `failure` | s11 |
| U with M | ruled call | **M** | the call is paid, **no** `rule-selection` line, `stop` and no `failure` in the projection | s7, s6 |
| M with the end of the run (the last event is stopped at its Commit) | all | **M** | projection with the cause and without a result | s6 |
| M with an open analysis whose subject that Commit supplies | all | **M** | one cut for it, no select | MEMBERS: "An analysis whose subject was supplied by the very Commit at which the run is stopped is one of them." |

## Neighbouring events

| Meeting | Wins | By |
|---|---|---|
| The last operand is stopped at its Commit, and the enclosing event would be refused, or no rule would fit it | the stop; the enclosing event has no line | s14 |
| An operand is refused or fails, and a stop is planned at the enclosing event | the operand; the planned visit never comes | s14; "A visit that never comes has none either." |
| A call is stopped at its Commit, and the first event of its body would be refused | the stop | E3-e: "Interrupt before normal drops or transfer." |
| An unmatched call inside an open analysis | U, and no cut | MEMBERS: "A call that no rule matches is no stop" |

## A limit of the build

| Pair | First | By |
|---|---|---|
| L (length of the result) with W, C, Z, Q, H | the others | s12 |
| L (length) with M | L: incomplete, without the line | s12 |
| L (workspace of a funded division, or kept digits) with Q, W | the others | s13: "after the WorkHold" |
| L (workspace) with C, H, M | L **may** come first | s13 |
| L (storage for the line, `memory guard`) with Q, W, C | the others: such an event never reaches its FullHold, and only one that has reached it can have this stop. A lack of storage for *their* line is incomplete without a stop line | "or of an event that has reached its FullHold" |
| L (`memory guard`) with H, M | **no order** | s13, last sentence |
| L (`stack guard`) with Q, H, W, M at the same call | **no order** | s13, last sentence |
| L (price, time, number of events, storage otherwise) with anything | **no order** | s13, last sentence |

Every run with L is incomplete and never a match, so no start can hold a build to these rows. A judge meets them all the same.

## Doubts of my own reading, before the second table

1. **Q with W, C, U, K, Z has no sentence of its own.** s2 names `hold` and `commit` and is silent on `before-quote`. s1 decides, but only by implication. It is just the place that edition 3's set misses.
2. **`hold` and the WorkHold.** Decided ("after FullHold"), but the word *hold* alone (E4-b: "A hold reserves without paying") fits both. A build that stops at the WorkHold differs only at H with C, and at every sized row in its fragments.
3. **`stack guard` with a refusal for work at the same call.** The stop has "the form of a stop at `hold`", with FullHold `[1,0]` and `unreserved` [W−1,C]. At W = 0 there is no such number. By the form the refusal should come first, but "For any other limit no order is fixed".
