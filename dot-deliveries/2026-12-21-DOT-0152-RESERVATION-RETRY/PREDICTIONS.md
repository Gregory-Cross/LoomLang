# Pre-execution predictions

Recorded 2026-12-21T22:20:54Z, before writing or running the enumerator.

**INFERENCE (desk derivation).** Let (P) be any one of Entry, Literal
or Empty Tuple, (R) Return, and (U) Unavailable. The labels and
exact bills of the three (P) selections remain distinct. These
symmetric counts are *per ordered selection of kinds*, not per
unordered pair or per equivalence class. Each matrix uses row = A,
column = B.

| Budget | PP | PR | PU | RR | RU | UU | Total histories over 25 | Histories with one loss | Tail succeeds | Tail returns stop | Delayed paid callbacks | Delayed free callbacks |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 0 | 6 | 6 | 6 | 6 | 6 | 6 | 150 | 64 | 6 | 144 | 0 | 16 |
| 1 | 22 | 10 | 14 | 6 | 6 | 6 | 366 | 208 | 66 | 300 | 72 | 4 |
| 2 | 28 | 10 | 14 | 6 | 6 | 6 | 420 | 244 | 318 | 102 | 18 | 4 |
| Sum | | | | | | | 936 | 516 | 390 | 546 | 90 | 24 |

- Two free calls have 6 shuffles of 2+2 steps. Paying plus free has
  10 shuffles of 3+2 steps. Free plus an immediate stopper has 5 shuffles
  in which the free read precedes the stop, and one with a later free read
  that returns the stop with no callback.
- Where either first commit is a stop, for each winner there is one
  schedule where the loser first reads Stopped, plus two initial-read
  orders before the winning commit, then the losing CAS and the re-read.
- At budget >=1 in PU, a stop winner has 3 histories (2 with loss).
  A debit winner has 3 histories if U starts after the debit and 8
  if U read before: 2 initial-read orders times 4 positions for the
  debit winner's callback in the chain after the debit CAS.
- At budget 1 in PP, either first debit winner leaves a stop request,
  so there are 3+8 histories per winner. At budget 2 the second debit
  wins too, adding one callback to that chain: 4+10 per first winner.
- When a paid winner eventually sees a stop before its callback, the
  late callback can be inserted at exactly one position in each of
  those chains. For free against an immediate stop, two of the five
  successful read paths put the stop before its callback.
- Expect exactly 150 nonoverlapping histories, 786 overlapping, and
  96 where the two successful callbacks run in the reverse order of
  their successful authorizations. Expect no baseline cap, discarded
  history or invariant failure; maximum 8 A/B steps, 10 including C.

**INFERENCE (control predictions).**

| Control | Prediction |
|---|---|
| Lost debit race, budget 1 | First paid commit stands; second request re-reads remaining 0 and stops with its own exact unpaid quote; first callback can occur afterward. |
| Retry still pays, budget 2 | Failed CAS rereads remaining 1; both debit once; callback order can be B then A even if reservation order is A then B. |
| Competing unavailable stops | First successful stop wins its cause, payload text and location; the request that lost replacement receives exactly that stop; C does too. |
| Delayed paid callback | Debit stays visible in the intervening stop; its already-authorized callback still runs once. |
| Delayed free callback | Free read while Running authorizes its callback; a stop can latch before this callback. C is different: its free read is after the stop, so it must not call back. |
| Unavailable proposal loses to debit | Its successful retried stop saves the post-debit accounting, not the first proposed snapshot. |

**PROPOSED (synthetic altered rules, not code changes).**

| Altered rule | Pre-run expected discriminator |
|---|---|
| stale balance on a CAS retry | A b=1 unit/unit race yields a different debit/stop decision; even b=2 can lose the earlier debit if the stale balance is used to build the replacement. |
| lost debit CAS treated as success | One paid callback can run without a debit commit, including b=1 unit/unit. |
| paid callback before commit | A paid callback appears before its successful CAS, or a request can call back and then fail. A simple final signature can hide the timing-only fault. |
| retain the losing unavailable reason | U/U with both reads before the first stop attempts a stale replacement; the losing result differs in reason even though the stored state is identical. |
| reopen Stopped on read | A later request bypasses the first stop; the final free C can improperly succeed even when the unchanged pair did not expose the policy. |
| cancel reserved callback if now Stopped | An intervening stop can cancel a successful prior authorization (paid or free). Debit already paid cannot make this cancellation valid. |
| check known zero before affordability, under Running only | Equivalent: a natural balance never fails the zero affordability check. |
| copy a saved stop by value at later reads | Equivalent under the declared full-value observations, not a statement about OCaml object identity, allocation, or a new permission to replace the meter state. |

These are interpretations and predictions, not executions or owner policy.

**Independent pencil cross-check.** Recorded 2026-12-21T22:20:59Z before checker construction.
A second desk derivation independently obtained 150/366/420 with the
same case split. It suggested a stronger bounded equivalence control:
compare Running balance contents instead of fresh state identity for
replacement. Every debit strictly decreases remaining; a stop changes
the tag irreversibly, and free reads never write, so no reachable
Running comparison can confuse two versions in this model. Predict
identical traces; this is not a replacement recommendation and does
not transfer to domains with a same-balance publication or reset.
A free tail detects sticky-stop versus running, not the exact remaining
amount by itself; the separate accounting comparison supplies that check.
