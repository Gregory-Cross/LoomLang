# Expected and proved

Written 2026-12-24T11:58:11Z. The numbers are those of [01-expected.md](01-expected.md), which was pushed before I opened a proof or a page. SOURCE, read and run here.

## Program 14

| Expected | As delivered | Now |
|---|---|---|
| 1, 2 store, then look up | proved | the same, in one statement (`store_then_look`) |
| 3 the store keeps the shape | proved, `change_full` | in the same statement |
| 4 the whole program, "last" said on the list of changes | proved, `typedReturns`, `lastNat` | the same |
| 5 prices | proved, exact, also for the whole run | the same |
| 6 the ending under any allowance | in the meaning of `Returns`; under a schedule only for runs that return | the same |
| 7 outside the table | could be read off `read_typed`, but stated nowhere | `outside`, `whole_outside`: no value. That it is a *failure*: run, not proved |
| 8 wrong shapes | in the report and in `rawRead`, not on a page | on the page of 14 and in the folder's README, with two examples in Lean |
| 9 for any program that has the two definitions | **missing**: `General.lean` speaks of a tree in Lean and of program 14 | `store_then_look`, `outside`, `prices`, `read_raw_any`, `change_raw_any` |

More than I expected: `rawMain`, what program 14 returns on any input whatever.

## Program 13 on edition 4

| Expected | Found |
|---|---|
| 1 a yes means the least distance, on any input | proved, `distanceRun` |
| 2 the same definitions as for edition 3 | yes, imported and not copied |
| 3 the same yes on both editions, on any input | proved, `same_yes`; the same *answer* isn't claimed |
| 4 the price of one xor | proved on bits: 23/1 for 31/2 |
| 5 "cheaper" as a measurement | yes. The formula 8·N work, N construction for N exclusive ors is marked as a count by hand; it agrees with my runs |
| 6 a no proves nothing | said |

One thing was in no text: 2 xor 0 is 1 in the old program and 2 in the new one, and the proof needs that only bits come so far. The report says it; the README does now.
