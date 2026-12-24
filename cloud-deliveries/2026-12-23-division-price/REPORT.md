# Is division priced too high in edition 4?

**Yes. A long division costs three times what it has to, and a long product twice.**

| Change of the outside reader | Verdict | Built |
|---|---|---|
| **1** · one sweep a round | **BEFORE THE FREEZE**, but with one sweep less than the reader wants: γ = 2B + 2K(B+1) + 2b + 3 | complete, `patches/1-division.patch` |
| **2** · nothing computed twice | **BEFORE THE FREEZE**, as a yes of its own | complete, alone or after 1 |
| **3** · shorter record lines | `L`: before the freeze, along with 1. The repeat in the Commit and the decimal form: **LATER EDITION** | no |
| **4** · digits that no step can read | **LATER EDITION**, with `compare` and `tuple` | no |
| **5** · shifting 0 | **BEFORE THE FREEZE** if 1 or 2 opens the files, else later | no. My estimate is half a day for someone, with its tests |

For a person who doesn't program: [OWNER.md](OWNER.md). The reasons and the strongest case for leaving the draft alone: [VERDICT.md](VERDICT.md). To install: [INSTALL.md](INSTALL.md).

## Still open

1. **The owner's yes.** The decision of 2026-12-22 names the count of Dot 0293. Change 1 replaces it. Change 2 needs a yes besides, since the digits of an answer then stand in the workspace before the construction check.
2. **A reader who isn't me** for the patches. The second evaluator's author read the pages and found 15 points; I mended the eight that mattered and three small ones. Nobody has read the mended sentences, and I wrote them after the last blind reading. No number or record changed with them.
3. **Windows: NOT RUN**, nothing of it: pinned compiler, launcher, source gate, the two image digests, `check_pins.py`.
4. **My count isn't the reader's.** The patches have mine. The reader's costs one sweep more and is NOT BUILT; INSTALL.md names the places.
5. **The series of fourteen patches** came out while I worked. Patch 1 goes on it but for one list of digests, patch 2 but for that and one paragraph. NOT finished there.
6. DECISIONS.md has no row yet for any of this, nor for the draft's five decisions.

## What was found

- **The crux.** A sweep that shifts and adds is one step for each place, not two. It is the column of `add` that edition 3 sells for one step. The draft's page allows a step "one digit of n **or** d"; at place 0 the new sweep reads one of each, as `add` does. Whoever keeps the old words pays 2 steps more in a whole division, not a sweep. ([2-STEPS.md](2-STEPS.md))
- **A better count that is as simple.** The last sweep can correct the remainder and read it out at once. Then γ is always the cost of the check n = dq+r plus 5, and no step is ever skipped, so the draft's *reserved* and *skipped* steps go from the page. ([3-OTHERS.md](3-OTHERS.md))
- **Change 2 breaks no promise of DESIGN.md.** The draft's own division already has the whole remainder in its buffer before the check. The one loss: a product can now end incomplete for lack of storage where it was refused before. ([4-STORAGE.md](4-STORAGE.md))
- **Whole programs:** 51 to 74 percent less work with both where numbers have 32 digits and more, 0 to 5 percent on numbers of one to three digits and on the shelf. ([5-PROGRAMS.md](5-PROGRAMS.md))
- **Where the count came from.** Three sweeps were taken over from an older page. No report ever asked whether they are needed. ([1-DECISIONS.md](1-DECISIONS.md))

## What was run

All on Linux, with gcc in place of the pinned compiler. Full list: [results/tests.txt](results/tests.txt). "Each" means patch 1, patch 2 alone, and both.

| What | Result |
|---|---|
| steps taken one by one, all numbers below 2^9 and 3,000 drawn pairs to 300 digits | 1,772,520 runs, every answer and count right; 12 planted faults noticed |
| drawn starts, compiled against evaluated: enough, exactly the price, one work less, one construction less, three stops from outside | 5,040 each, **0 different** |
| the same starts, evaluator against a second evaluator written from the pages alone | 5,040 each, **0 different** |
| the set of edition 4, 552 documents, records by that second evaluator | 1,104 of 1,104 each; compiled 2,208 runs each, none different |
| edition 3's 434 documents, evaluator | PASS each, no byte changed |
| the same, compiled | 421 run each and none differs, 13 can't run, as with the draft |
| the 13 older suites, 14 compiled suites, the integration tests | pass each |
| ten faults planted in evaluator, runtime and planner, on the tree with both patches | **10 of 10 noticed** |

**The expected records** come from two programs that an earlier delivery and an earlier review had written from the page alone. A subagent changed each separately, with the new pages and without sight of evaluator, runtime or my price code. They agree on 7,200 further runs for each variant. Two documents each alone see one of the ten faults, so they must stay in the set.

## Lean

Both changes are proved, at the level of single digits and for all numbers: the list of steps, made from the two widths alone, forms quotient and remainder (and with change 2 also the product), and its length is γ. 674 theorems stood there. **No statement changes its words;** 314 rest on a changed price or range, 360 are untouched, 60 are new. By hand only one old proof had to be edited. I ran all nine checks of the folder myself, from nothing, for each patch: exit 0. The Lean text also gives the records' answers of all 552 documents of each new set, a third witness beside the two evaluators. What Lean can't say is that one entry is one step. For change 2 without change 1 there is no Lean text. ([LEAN.md](LEAN.md))

## NOT RUN, and what I estimate

| What | Estimate |
|---|---|
| changes 3, 4 and 5 in any program | 5: half a day. 3 and 4: not estimated, since I advise a later edition |
| Windows | part of the steps 10 and 11 that the draft needs anyway |
| the earlier banks of 816 and 207 changed programs against the new set | – |
| the evaluator's probe image | – |
| lack of storage, brought about in a compiled program. That the page's sentence on it holds is from reading | – |

A mistake of mine on the way: I deleted a scratch folder while two old suites for patch 1 still wrote into it. Both were run again, and the list shows the second runs.

Lessons: a price that covers a proved schedule can still be too high, since nobody asks whether the schedule is needed; compare each price with the price of checking the answer, and look twice at every factor that is a number of passes (here 3 and 2).
New ideas: PROPOSED (1) a row in each price report "cost of the answer against cost of its check" (editions); (2) keep the machine that takes the steps and refuses an action that reads or changes too much, `checks/steps.c`, as a standing test of a schedule (editions, trusted checker); (3) let the set's builder make new grants when a price changes, as `tools/setbuild.py` does, so that a price can still move late (tests); (4) a later edition makes one new rule for α and one for the record's repeats, over all rows at once (editions); (5) the start's data take a fifth of all record bytes, more than any repeat that was proposed to go (records).
