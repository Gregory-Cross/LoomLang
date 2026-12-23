Wed Dec 23 04:53:23 UTC 2026

# Expected, before opening the author's rule, scripts and records

Read so far: REPORT.md of the delivery, E3's pages, descriptor `names`, the evaluator's formation code, and the
Lean text of the names theorem (its report, `Translate.lean`, `Run.lean`). NOT opened: RULE.md, any EXPECTED-*, OLD-*, script or log.

## The rule, member by member (my reading of the decision)

A counter starts at 0. It moves by one at each COMMITTED formation: natural add and sub, the two compare rows, length of a
tuple, tuple, case. That value is written `["formed",k]`. Nothing else forms (entry, call, local, literal, get, every
wrong kind, analysis, matching, let, return). A refusal and a stop before the quote or under the hold move nothing. A stop
after commit has formed.

| Place | Rule |
|---|---|
| Stage fragment and `publication` of a formation | `reference` is `["formed",k]`; `interned` is absent in both; `slots` hold the names of the children by order of forming |
| `primitive.result_source.reference` | same k; for a wrong kind or `get` outside, the admitted none as today |
| every other place of a name: `source.reference`, `source.operands`, `bindings`, `prepayment`, `completed` of all pending lists, `contribution_reads`, `operand_headers`, `digit_reads`, `accesses` (`reference`, `obtained_reference`), `ready_arguments`, `substitution`, `argument_reference(s)`, `subject_reference`, `selection.binding`, let-extension `reference`, `private_projection_accesses` | the name of the very value that arrived there by data flow, not of an equal one |
| payload of an order value | the admitted empty tuple (no event forms it) |
| pool labels, `admitted_input`, `canonical_zero`, builtin names | as today. Under the literal reading a value formed EQUAL to one of them still gets the next k |
| `result`, `failure.payload.arguments`, prices, balances, visits, activations, `paid_event`, `stop`, `selected_debit`, `available`, `cause` | byte for byte as today: they are contents or counts |
| choice of route, matching, coverage | unchanged; equal widths are scanned to the first difference also between two names of one value, and one name on both sides |
| pre-entry reports, tool errors | unchanged |
| line order, member order, final LF | unchanged |

An old name does not determine a new one (two equal formations share the old name), so no table of names can translate a
record. The translation needs data flow. The Lean `translate` goes the other way, NEW to OLD, and works on a cut-down record
(place, price, balances, operand names, key, name). It can't turn a present record into the new one, nor see most of the
members in the table. So it gives (i) by `newRun` a new cut record from the start, (ii) by `translate` a check of the author's
records against the present ones. For whole bytes I expect to need a third source: a scratch build of the reference evaluator
whose formation lookups always miss and which omits `interned`.

## Predictions by hand (a3a/a3b, enough allowance)

1. MixB: two formations with different contents. Names stay formed 1 and formed 2; the only change is four removed `interned`.
2. `tuple(add(1,1), add(1,1))`, no 2 in the pool: today 1, 1, tuple 2 with slots [1,1]; new 1, 2, tuple 3 with slots [1,2].
3. `let a = 1+1 in let b = 1+1 in tuple(b,a)`: slots [2,1]. A last-equal rule gives [2,2], a first-equal rule [1,1].
4. Input 5, body `add(p, 0)`: today the pool label of 5, `interned` true; new `["formed",1]`. Projection still 5, but
   `private_projection_accesses` says `["formed",1]`.
5. `sub(1,1)` twice with 0 in the pool: today canonical zero twice; new formed 1 and formed 2, and `canonical_zero` stays in the context.
6. `tuple()` formed: next number. `compare(1,1)`: next number, slot = admitted empty tuple.
7. `case option 0 tuple()` formed: tuple is 1, case is 2. In a wrong-kind result none stays the admitted name.
8. Two equal sums, stop at the second: before-quote and hold show one formation and only name 1; commit shows name 2.
9. Refused for construction at the second: as hold, name 2 never appears.
10. A rule `case(x) = x` on a formed case: `obtained_reference` is the payload's own number.

## What I expect of the author's result

Likely true: names in rows, slots and results of the 40. Doubtful: names in structural lines (substitution, subject_origin
neighbours), failure arguments, pending lists, and equal values that came by two routes (get from a tuple of equal fields).
Doubtful: whether values equal to document values are renumbered. The report keeps the literal rule "provisional".
The visit fault in `ready-visit/` belongs to an earlier model; it can't touch names.

## How I will try to break it

Scratch build with always-miss names on the 40 starts, bytes against the author's. Lean `newRun` and `translate` on the same.
Planted faults: first-equal alias, last-equal alias, one kept `interned`, one swapped name in a structural line.
Starts of my own: predictions 2 to 10, both observers, failure, use of a dead equal value, zero, constants.
