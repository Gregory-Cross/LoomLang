# Twenty-four planted faults

SOURCE: run here on Linux, each fault alone in a copy of the tree with the patch for main (`tools/faults.py`). They are mine and none of them is among the author's 22. The kept tests that ran for each: the starts of `a1_hand.py`, its twins and wrong texts (mingw), `plan_runs`, `call_shapes`, `arm_shapes`, `rule_shapes`, `bundle_files`, `a1_frames`, `a1_compared`, and for a fault that none of these saw also the starts of `a1_jumps` and `a1_rules`. On the right tree all end with exit 0. The last column: how many of 120 runs of my own programs differ or have no image.

**19 are noticed. Five are not: 11, 12, 14, 16, 17.** They are all about sizes. The patch itself has the right sizes in all that I ran.

| # | Fault | Where | Noticed by | Of my 120 runs |
|---|---|---|---|---|
| 1 | the argument of a call handed over names the new activation as its payer | runtime | `a1_compared`, `a1_hand` starts | 32 |
| 2 | the waiting call's visit is read anew at the hand over | runtime | `a1_hand` starts, `a1_hand` twins and texts | 4 |
| 3 | each hand over counts as one more level | runtime | `a1_compared`, `a1_hand` twins and texts | 0 |
| 4 | the mark that a call took this argument goes at the hand over | runtime | `a1_compared`, `a1_hand` starts, `a1_hand` twins and texts | 32 |
| 5 | an argument names the call as its payment | runtime | `a1_compared`, `a1_hand` starts | 32 |
| 6 | the handed site stays set after the receipt | runtime | `a1_compared`, `a1_hand` starts, `a1_hand` twins and texts | 72 |
| 7 | the open frames of a record go by the last call | runtime | `a1_hand` starts, `a1_hand` twins and texts | 26 |
| 8 | the value goes to the place of the last call | runtime | `a1_compared`, `a1_hand` starts, `a1_hand` twins and texts | 66 |
| 9 | the hand over writes all but the last argument | runtime | `a1_compared` | 38 |
| 10 | the else of an analysis isn't seen as last place | lowering | `a1_compared`, `a1_hand` starts, `a1_hand` twins and texts, `plan_runs` | 94 |
| 11 | the array of the waiting caller has the room of the narrowest call | lowering | **none**. With patch 5: `a1_hand` starts, `a1_hand` twins and texts | 18 |
| 12 | the array has room for the first call alone | lowering | **none**. With patch 5: `a1_hand` starts, `a1_hand` twins and texts | 18 |
| 13 | the tables count a frame with its first definition's needs | lowering | `a1_hand` starts, `a1_hand` twins and texts, `plan_runs` | 2 |
| 14 | the tables go on for one hand over only | lowering | **none**. With patch 5: `a1_hand` starts, `a1_hand` twins and texts | 2 |
| 15 | open subjects are counted as without hand over | lowering | `plan_runs` | 0 |
| 16 | the stack bound leaves the driver's frame out | stack bound | **none**. With patch 5: `a1_frames` | 0 |
| 17 | the stack bound takes the smallest member of a group | stack bound | **none**. With patch 5: `a1_frames` | 0 |
| 18 | a group's driver has no way for calls that wait | lowering | `a1_compared`, `a1_hand` starts, `a1_hand` twins and texts, `plan_runs` | 100 |
| 19 | the image check takes a driver's call after any comparison | image check | `a1_hand` twins and texts | 0 |
| 20 | the image check doesn't ask what a definition says after a hand over | image check | `a1_hand` twins and texts | 0 |
| 21 | the image check forgets the releases before a hand over | image check | `a1_hand` twins and texts | 0 |
| 22 | a program whose entry is called in last place alone has no function for it | lowering | `call_shapes`, `a1_hand` starts, `a1_hand` twins and texts, `plan_runs` | 20 |
| 23 | the check of the frame for left values is gone | runtime | `a1_hand` twins and texts | 0 |
| 24 | the hand over leaves the call's set of arguments closed | runtime | `a1_compared`, `a1_hand` starts, `a1_hand` twins and texts | 58 |
(`a1_frames` ran in the first round only for the five without a notice. For the other 19 it is NOT RUN.)

## The five

**11 and 12: the array is too small.** This is the bad kind. The definition that hands over writes past the array into the frame of the caller. The build says nothing, and neither does the check of the image. In the runs that I looked at the runtime then stopped with exit 2 ("retired ticket", "ticket index", "block comparison"), but that is luck of the layout. `plan_runs.py` does compare the arguments with the room, but none of its programs has a group in which a later call is wider than the first.

**14: the tables count only one hand over.** The table of tickets is too small when the third definition of a row has the largest frame. The run stops with a fault. No kept start has such a row.

**16 and 17: the stack bound is too small.** No program shows it, since no run comes near the bound. The author's `gate.py` counts the bound a second time, but it isn't a kept test. The PC compares a manifest with a bound that the same function has made.

## What closes them (PROPOSED)

| Patch | What | Effect, seen here |
|---|---|---|
| [`patches/4-room-check.patch`](patches/4-room-check.patch), two lines | the check of the text counts the widest call anew | 11 and 12 get no image: "Print room for a driver's calls" |
| [`patches/5-kept-tests.patch`](patches/5-kept-tests.patch) | one start more in `a1_hand.json`, a row of three definitions with 1, 2 and 6 parameters. One row more in `a1_frames.py`, a circle through a driver | 11, 12, 14, 16 and 17 are each noticed. The right tree still ends with exit 0 |

Both go on the patch for main and on the one for the nine, with patch 2 or without. With patch 2, patch 4 isn't needed: the size stands in the driver and is counted anew there. Patch 5 doesn't go on the variant for edition 4 only, whose starts stand under a4-pair.
