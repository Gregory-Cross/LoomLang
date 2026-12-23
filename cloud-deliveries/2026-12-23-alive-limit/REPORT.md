# Review · The limit on what is alive at one time

**Verdicts**

| Delivery | Verdict | Why |
|---|---|---|
| dot/0344, an evaluator | **PASS WITH NITS** | Its results come out again byte for byte, and it agrees with four other models on 1,300 of my programs. It was written from the draft on branch `claude/cloud-2026-12-23-limit-on-live-memory`, not from DESIGN.md, so it is no evidence about the design's words. It has no failure as E3 has it, and an analysis without else has no answer when no arm fits. |
| dot/0452, the size of an open call | **PASS WITH NITS** | The recurrence is right and its 2,000 results come out again. The recommendation isn't supported: it compares with one other rule only, and its storage factor 8+3D depends on the program as well. |
| dot/0459, page and two models | **RETURN** (the page) | The models are right in every number. The page isn't fit as an edition's text: it differs from E3 where an arm is missing and where no rule fits, leaves out wrong kinds and planned stops, takes the peak over paid events only, and doesn't say when a visit is numbered. PAGE-R1.md replaces it. |
| dot/0464, the trial | **PASS WITH NITS** (as a trial, not to install) | Off, it changes no byte; on, it counts right in 7,600 runs. To repair: exponential time on shared operands, a live stop whose record doesn't give the limit or the shortfall, a peak too small at a planned stop after the hold. |

**Still open**
1. The owner's three questions in OWNER.md: what an open call counts, whether L is required, which edition.
2. My lean on the first departs from the design's proposal: *an open call counts one cell, and one for each thing it keeps while it waits for another call.* PAGE-R1.md is written that way and holds the other text too. It needs a review by someone else, as does the page.
3. The storage of a whole run is **not** bounded by L today. A program with a peak of 83 makes the evaluator take 4,975 MB, all of it to print the result. During the run I found no break, and 03-open-call.md has a proof for a suitable evaluator.
4. NOT RUN: anything compiled (its runtime needs Windows), the probe image, the source gate, Lean, storage failures of the host, planned stops outside the axes test, PAGE-R1's new record fields.
5. Other branches of the same day bear on this subject (`..limit-on-live-memory`, `..live-memory-both-rules`, `..review-of-live-memory`, `..how-deep`). I saw their names, and of the first the list of its files; I read none of them. Someone should compare.

**What was asked, and where**

| Part | File | In one line |
|---|---|---|
| 1 | 01-hand.md | 13 programs by hand, pushed before I opened a branch; all numbers held. Eight places where §15.13 doesn't settle a reading |
| 2 | 02-review.md | the page follows the design in its numbers; six decisions in it that the owner hasn't made |
| 3 | 03-open-call.md | five rules compared; the proposal charges 203 cells for a run that builds nothing |
| 4 | 03-open-call.md | proof for the run, and the program that breaks it at the end |
| 5 | 02-review.md | off: 936 suite runs, 200 E3 starts, 250 drawn programs the same. On: 0 to 18 % more time |
| 6 | 02-review.md | work, construction, live; the peak of a return or failure doesn't depend on the grants, that of a cut does |
| 7 | 04-compiled.md | one check in six places, one place where a block dies; the depth of 64 stays a limit of the build |
| 8 | PAGE-R1.md | the page as a new text |
| 9 | OWNER.md | three questions |
| scripts | tools/ | with README.md and results.txt |

**Evidence.** SOURCE: my evaluator, a second one by a reader who saw only the page, the three models and the real evaluator agree on 1,300 drawn programs with four settings of the grants (the model of 0344 at ample grants only). On 600 more with wrong kinds, mine and the real one agree. Twelve planted faults: the contributor's 2,000 programs, which are 18 shapes, show 8 of them, mine 12. A planted fault in the patch's switch was found by the comparison of the suites.
My own set missed one fault at first (an argument let go at the match); I added 300 programs for it.
Parts done by subagents: the blind evaluator, and the first reading of the compiled runtime, whose main lines I checked.

Lessons: count the distinct shapes of drawn programs and not the draws, and plant faults in the evaluator to see which of them the set can show at all.
New ideas: print a result as a list of blocks with names, each once, beside the tree (records, projection, compiled output), so that its length is bounded by what is alive; and let the manifest of a build name each limit of the host (64 open calls, 4,000,000 bytes) in one table that a stop refers to.
