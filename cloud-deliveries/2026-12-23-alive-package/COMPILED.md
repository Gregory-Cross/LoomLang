# What a compiled program must do for the limit

**It already lets go of every value where the page says. What is missing is counting, one check and the record.** Q1 to Q3 are the owner's questions, here under the leans of OWNER.md.

INFERENCE, tested: a subagent put a meter of about 30 lines into the C text of the runtime, in memory only. Against the first reader's counter: 3,872 runs, 60,939 checks, no difference. I repeated it against my own counter and my own draw: 1,068 runs, 11,991 checks, no difference (`tools/compiled/`, `results/compiled.txt`). SOURCE lines are in [FINDINGS.md](tools/compiled/FINDINGS.md); I checked those named here.

## Which values it lets go, and where

| Value | Has to go | Today |
|---|---|---|
| operands of an operation | after its Commit, when the result has its owner | so |
| subject of an analysis | after the payload has its owner, before the branch or the else | so |
| binder of a let or a branch, variable of a rule | after the body, or at a jump | so |
| parameters | at the return or the jump, also those that rules hide | so |
| parts of a dead value | with the value, before the next check | so |
| arguments that no rule fits | never | such a program is refused by the compiler |

A development build keeps dead blocks in store, so the sum must be taken where a block ends (`expire` in `a1_runtime.c`) and not where memory is given back.

## What it needs

- **From the compiler:** the limit L in the start, and for each written call one number: how many places it keeps. The runtime also has to be told which calls are jumps; the compiler knows that already. A site that serves both operands is compiled as two copies today, and each copy has its own number (1, 2, 2, 3 for three calls inside each other's sharing). If the copies ever become one, one number isn't enough.
- **In the runtime:** two sums. Values: add the construction at a Commit, take off a block's share where it ends (a number its width, else 1 + its fields). Calls: add 1 + kept at a call, take it off at the return.
- **The check** fits in one place, the head of `prepare_stop`, which every event with a price for construction and every call passes after its other checks and before it makes anything. The entry must be sent through it too. It then comes before a stop at "hold" and before the guard of the stack, as it should.
- **The refusal** can copy that of construction. Three traps: `STOPPED` asks only for a stop by the schedule; the line "unreached" of a call by rules has "WorkCheck" fixed; an unknown state is written as if it had been paid.

## Would today's tests notice a mistake?

| Mistake | Noticed today? |
|---|---|
| the compiler prints a release late, early or not at all | yes: its own check of each definition, `check_image.py`, `plan_runs.py` |
| a value is never let go | yes: the count of blocks at the end |
| **the runtime lets go too late, but before the end** | **no.** Planted: 51 of 51 programs gave the same bytes, and the parts of three kept test sets that were run passed. The meter saw it in 29 of the 51 |
| a wrong share, a wrong number of kept places, a jump that is charged | no |
| the check in the wrong place | no |

So the limit turns a harmless delay into a wrong stop. No step below should go in before a kept test that runs drawn programs at L just enough and one less and compares every check with the reference. A second cheap one: both sums are 0 after the end.

## How large

PROPOSED steps; the line counts are estimates of the subagent.

| Step | Lines | Waits for |
|---|---:|---|
| 1. Profile and third grant | 40 | the edition |
| 2. Number of kept places for each call | 30 | Q1 |
| 3. The two sums | 25 | Q1 |
| 4. The check and the new stop | 30 | 3 |
| 5. The record | 60 | the page |
| 6. The answer as a list | 120 | Q3 only, can go alone |
| 7. The check of plans, the kept tests, the comparer | 410 | 1–5 |

About 185 lines of product without the list. Q1 = B costs about the same. **Q2 is where the owner's answer matters most:** letting go at the last read is some 300 lines more, and the record of a rule's variable now takes its origin from the parameter, which would then be gone (`a1_rules.h`). A call in last place that lets go of everything (Q2 = B) needs a release before the call in place of after it. NOT TRIED.

**NOT RUN:** Windows and the pinned compiler, development builds and the observer linked-exact under the meter, `a1_release`, `a1_jumps`, `a1_rules`, `e3_stops`, and a live refusal's record against the reference: the meter writes no LiveCheck fragment.
