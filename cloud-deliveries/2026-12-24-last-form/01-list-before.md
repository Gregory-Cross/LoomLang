# 1. The list made before opening part A

Written 2026-12-24T20:39:43Z from main 9100b7f1 alone. No file of the two parts had been opened. Everything here is INFERENCE from the named lines unless marked otherwise.

The change: a compiled program of edition 4 that meets its own limit on open calls ends with exit 3, not 0.

## What decides the exit today (SOURCE)

- `compiler/m2/runtime/a1_runtime.c`: at a call that isn't last, at level A1_DEPTH, the stop gets the cause `stack guard`, state HOST and `r->controlled=true`. A **scheduled** stop sets the same `controlled`.
- The end of `m1_program_run`: `fault` gives INVALID; then `resource` or `transport_stop` gives INCOMPLETE with that reason; then DONE with HOST, not planted and not controlled, gives INCOMPLETE with `memory guard`.
- `compiler/m2/integration/child.c`, `finish`: DONE and REPORT give 0, INCOMPLETE 3 with `m1 child: REASON` on standard error, INJECTED 4, else 2.

## Files that must change

| # | File | Why |
|---|---|---|
| 1 | `runtime/a1_runtime.c` | The limit must be told apart from a scheduled stop, only for edition 4, and as the **last** branch: a fault, a failed store or a failed output must keep its own reason. |
| 2 | `a1_compare.py` | `RESOURCE_ERRORS` doesn't know the new words, so `diagnostic` would call a right stop inexact; `resource_stop` and `interrupted` accept only the `memory guard` record. An edition 4 image that ends its limit with 0 must no longer count as a controlled stop, and an edition 3 image that ends it with 3 must not begin to. |
| 3 | `development/stream_compare.py` | It reads the guard's record live and demands `image exit 0` for agreement. The verdict stays "incomplete"; the pair (record, exit, words) must fit. |
| 4 | the test set of edition 4: `run.py` (`before_the_stop` demands code 0 and no message), `cases.py`, `README.md`, seal | They carry the old pair. |
| 5 | tools that run images of edition 4 to the limit: the edition 4 counterparts of `plan_runs.py`, `e3_stops.py`, `a1_jumps.py`, `a1_sparse.py` | Each reads exit 0 together with `stack guard`. |
| 6 | the page of edition 4: how runs end, the boundary section, any sentence listing exits, any sentence on what a reader may take from an exit | The decision. |
| 7 | `compiler/m2/CONFORMANCE.md`, "Controlled stack stops" | It says how such a run is compared. |
| 8 | digests: the page's digest in the descriptor, the seal of the set, the freeze sheet, any pin of `a1_runtime.c`, `a1_compare.py` or `run.py` | `compiler/check_pins.py` finds them. |

`child.c` need **not** change: INCOMPLETE already gives 3 and prints the reason. If A changes it, I want to know why.

## What mustn't change

1. Every image of editions 1 to 3: its bytes, its exit 0 at the limit, and its verdicts.
2. Standard output of the limited run: the same lines up to and including the stop record, the cuts of open subjects and the projection.
3. The verdict of a limited run: never agreement; "incomplete" if all lines before the stop are right, "established mismatch" if one is wrong. A wrong line before the limit must not be excused by exit 3.
4. A stop or cut asked for by the schedule: exit 0, also when its cause is spelled `stack guard` by the document. The exit must not be read off the text.
5. Result, failure, cut by an allowance, report: 0. Refusal: 2. A memory guard: 3 with its own words.
6. The reference evaluator, all its records and exits; the Rust one, the playground, the Lean texts.
7. A last call at the limit (no new level) goes on; the limit stays 64.
8. If the limit's line is out and storage or output then fails, the reason is that failure, with exit 3 (or 4 in a planted run), and the comparer must not count the run as a clean limit stop.
9. What is held at close: nothing leaks on the new path, and the live line says `incomplete`.

## Questions I take to A

a. Does a refusal due by the page, in a program that would also meet the limit, still give 2? The refusal comes before entry, so it should.
b. Is the case 8 tested with a fault in each of the two channels?
c. Does any script treat every exit 3 as "memory", for example the launcher or `receipts.py`?
d. Does a caller that reads only exit 0 or 2 now report "no answer" and not "refused"?
