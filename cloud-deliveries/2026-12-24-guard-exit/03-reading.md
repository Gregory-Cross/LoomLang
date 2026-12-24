# 3 · The patch, line by line

SOURCE: `guard/stack-guard.patch` at 7e08c8ab, on edition 4's tree. Runs: part 4.

| Hunk | Verdict |
|---|---|
| `a1_runtime.c`, `event_step`: in edition 4 `deep` sets the state and no longer `controlled` | **right**, taken as it is |
| the same file, the end: `if (status==M1_INCOMPLETE && r.stop==HOST && !r.controlled && r.cause==stack_guard && !r.resource && !r.transport_stop) r.fault=stack_guard;` | right, but it repeats the conditions of the branch above it. Mine is one line inside that branch: `if (r.cause==stack_guard) r.fault=stack_guard;` |
| `a1_hand.py`: a faulty program at the limit now gives 3 | right |
| page, E4-e and E4-f | **not enough**: "**Exit:** 0 for every run that has a projection" stays, and an own stop has a projection. A blind reader called it "a contradiction by the letter" (part 5) |
| `pins.json` | right for its page |

**What it leaves out**
1. `a1_compare.py`. With exit 3 and `m1 child: stack guard` the conclusion is "incomplete", but beside it the receipt says comparison "established mismatch" and `invalid_capture`, for an honest image. With exit 0 it said neither. SOURCE: my test in `broken_off_test.py` fails without the repair.
2. A kept test for a right program at its limit in edition 4. With the patch only a program with a planted fault gets there. Now `calls`, `calls-ordered`, `calls-late` in `a4_ends.py`, with four twins. Their streams come from the evaluator.
3. The comment in `a1.h`, and one half sentence in `WORDS.md`.

**The four cases that were asked for**

| Case | Why it holds |
|---|---|
| a stop that the start orders with the same words, also at the limit's own call | `prepare_stop` runs before `deep` acts, and sets `controlled` for an order at `hold`. For `before-quote` this code isn't reached. Exit 0 |
| a plan that comes too late (`commit` of that call, or a later visit) | nothing has set `controlled`: exit 3 |
| storage runs out, or the output closes, after the stop's line | `resource` or `transport_stop` is looked at first: exit 3 with *that* reason, as before |
| standard error closed or full | the words are lost, and `finish` doesn't look at the result of `fprintf`: exit 3 |

One more: if the work ends just at the limit's call, the refusal comes first and the exit is 0.
