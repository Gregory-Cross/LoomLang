# Predictions, written before checking

Written (UTC): `2026-12-21T20:49:16Z`

These predictions are for the selected serial direct-call desk scenario, not observations from OCaml.

- Outer: `natural_bits Sub`, measured widths 1 and 1, `(A,R,T,W; total)=(2,1,0,1;4)`.
- Inner: `natural_bits Add` on 1 and 1, `(2,2,0,1;5)`; for the unavailable case instead supply `Unavailable {event=Arithmetic Add; reason="synthetic missing safe bound for inner add"}` with no invoice.
- Later: `structural Return`, `(0,0,0,0;0)`.

Balances below are `(budget, used, remaining)`. `I` is an insufficient stop for Add at `inner` with its known invoice and accounting `(8,4,4)`. `U` is an unavailable stop for Add at `inner`, which has the literal reason, no invoice, and accounting `(9,4,5)`. `O` is an insufficient stop for Sub at `outer`, with its invoice and accounting `(3,0,3)`. All three have failed-operation debit zero. `Raised` is the caught sentinel for that fixture, not a returned value or meter stop.

| Case | Fresh | Outer callback | Inner callback | Inner result (account) | Outer result (account) | Later callback | Later result (account) | Callback totals (outer,inner,later); markers raised/caught |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| inner-insufficient | (8,0,8) | (8,4,4) | no | Error I (8,4,4) | Raised (8,4,4) | no | Error I (8,4,4) | 1,0,0; 1/1 |
| inner-success | (9,0,9) | (9,4,5) | (9,9,0) | Ok "inner-ok" (9,9,0) | Raised (9,9,0) | (9,9,0) | Ok "later-ok" (9,9,0) | 1,1,1; 1/1 |
| inner-unavailable | (9,0,9) | (9,4,5) | no | Error U (9,4,5) | Raised (9,4,5) | no | Error U (9,4,5) | 1,0,0; 1/1 |
| outer-refusal | (3,0,3) | no | no | not attempted | Error O (3,0,3) | no | Error O (3,0,3) | 0,0,0; 0/0 |

In reached outer callbacks, the marker follows the inner result; the snapshots at the raise and immediately outside it must have identical account and stop fields. Except for the three stops given above, `stopped()` reads absent. The later attempt sees the exact state after the outer outcome; every failure replays the full original stop, not merely its code. Expected trace sizes, including `fresh`, `outer.raise` when reached and `later.request`: 7, 9, 7, 4 (27 total, maximum 9).

Expected detector controls, in the same case order. Each is a planted error in the mutable desk model only. For a shifted trace, the phase listed is the expected phase at the first differing observation.

| Mutation | inner-insufficient | inner-success | inner-unavailable | outer-refusal |
| --- | --- | --- | --- | --- |
| Roll back to the pre-outer state on marker | outer.outcome (account) | outer.outcome (account) | outer.outcome (account) | unchanged |
| Return the old stop with only its location replaced by `later` | later.outcome (result stop location) | unchanged | later.outcome (result stop location) | later.outcome (result stop location) |
| Invoke build after a newly refused known estimate | inner.outcome (extra inner.enter) | unchanged | unchanged | outer.outcome (extra outer.enter) |

These mutations are negative controls for the test, not claims about the source.
