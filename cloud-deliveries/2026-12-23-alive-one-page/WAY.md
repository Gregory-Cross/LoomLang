# The way there

**Build on** `patches/1-evaluator.patch` and `patches/2-result-as-blocks.patch`, both on d2a6cc4. The first is patch 1 (scope) of live-memory-both-rules, carried over to frozen edition 3. That took away about half of it, since edition 3 now has its names by number and lets go at a jump. I changed three things in it: what an open call counts, the number `largest_alive` at a stop at "hold", and one name. The second is new.

| Step | What | Depends on |
|---|---|---|
| 1 | The owner's three answers, and a row in the register that the limit comes after the seven operations | – |
| 2 | The edition of the seven operations, unchanged by this. Its patches: seven-in-todays-evaluator | – |
| 3 | Patch 1 on top of it. Tried: `git apply --3way` leaves four conflicts, all small (the list of profiles twice, the rows, the bodies of a commit). **Two things remain wrong without an error**: a division by y > 0 that measures its result has no LiveCheck, and quotient, remainder and tuple need their own costs. The branch merge names both and has 19 tests that catch them. That only these two remain is INFERENCE, by reading. The merged file: NOT BUILT | 1, 2 |
| 4 | Patch 2 | 1 (Q3) |
| 5 | What neither patch has: new pins in `run.py` and the two site tables, probe image, guard marks for the comparison with L, a descriptor file, `playground` and `docs/start` for the list | 3, 4 |
| 6 | A small kept suite: the ten programs in tools/ with L and with one less, a shared operand with a call in it, a jump from a rule's body, each planned stop, the starts of merge with a division | 5 |
| 7 | A review by somebody who has written none of this, with an evaluator from PAGE.md alone. Then the freeze | 6 |
| 8 | Compiled: deep's patch for the depth first, then the list, then the checks. Decide Q2 again before the last | 7 |
| 9 | Lean: names for formed values and a mark where a call begins | 7 |

**Kept as evidence or tools:** the ten programs, the drawn programs and evaluators of all branches (they test values and owners whatever a call counts); the proofs of *both* for scope, with the rooms replaced; PAGE-R1's owners' table, from which PAGE.md grew; merge's tests.

**Thrown away**

| What | Why |
|---|---|
| limit: patches 1 and 2; review: `2-room-once.patch` | replaced by *both*, which has their repairs |
| both: patch 2 and 4 (pins) | the base has moved |
| both: patch 3 and the text for last read | kept aside, only for "no" on Q2 |
| alive: `call-rule.patch`, `hold-peak.patch`, and dot/0464 | an experiment that adds up all values at each event; the shared operand is wrong in it |
| merge: M1, M2 and their pins | the base has moved; its corrections for names and bodies are in the seven's patches now |
| the size of a frame as a rule | only for "no" on Q1; the text is in A-g |
