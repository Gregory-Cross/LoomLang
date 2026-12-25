# The sentences of patches 11 and 12: who guards them?

SOURCE: the diffs of 765beb4 (patch 11) and 9996242 (patch 12), counted from 834b298 as patch 1. Every row with a planted breach was run: [limits.py](limits.py) plants one in the runtime of a scratch copy and runs the kept tests, on Linux with the stand-ins of `claude/cloud-2026-12-24-edition-four-final` (set/linux). Not on Windows and not with the pinned compiler: NOT RUN.

**In one sentence:** a set of starts can guard what a *start* orders, and where the program's own limit must stand back behind that order. What the program itself writes at its limit only tests of compiled programs can see, and for four breaches edition 4's kept tests saw nothing. `e4-gaps.patch` closes these four.

| Sentence | Can a start guard it? | Planted breach | Noticed by |
|---|---|---|---|
| A stop at `commit` ends the run, also at a last event or at a call that no rule fits | yes, in any evaluator | the run goes on after a call's Commit | set: `ruled-call-stopped-commit`; in `ev.py` also `meets-ruled-call-commit-no-rule` alone (trial 276) |
| A stop before the quote comes before every refusal, the certified one too | yes | the check of work comes first | set: `meets-ruled-call-before-work`; for the certified one `meets-certified-before-work` alone (trial 278b) |
| The bound comes after a refusal of that call | only with a compiled program: an evaluator has no bound | the bound comes first | set: `64-open-and-no-work-for-one-more`, alone |
| ... after a stop ordered before its quote | the same | the bound comes first | set: `64-open-and-a-stop-before-one-more`, alone |
| ... after a stop ordered at its `hold` | the same | the bound comes first | set: `64-open-and-a-hold-at-one-more`; `a4_ends.py`: `calls-ordered` |
| ... and before its Commit | the same | the call is paid, then stopped | `a4_ends.py`: `calls`; and the same start of the set |
| The record says nothing of any other limit | no | the limit on a result's length writes a stop | `a4_ends.py`: `record-shl`, `record-second-visit` |
| A lack of storage is told only between FullHold and Commit (patch 12) | no | told at an event that is refused for construction | `a4_storage.py`: `funded-refused`, `mul-refused` |
| MEMBERS: `after` is `hold` for a stop of the build | no | it says `commit` | `a4_ends.py`: `calls` |
| **`memory guard` doesn't come before a stop ordered at `hold`** | no | it does, at an operation of edition 4 | **nothing.** Now `e4_gaps.py` |
| **MEMBERS: a call that a stop of the build interrupts has no `rule-selection` line** (patch 12) | no | it has one | nothing of edition 4; `a1_rules.py` of edition 3. Now `e4_gaps.py` |
| **After that stop come the cuts of the open analyses** ("the lines that follow a stop") | no | there are none | nothing of edition 4; `a1_rules.py`, `a1_analysis.py` of edition 3. Now `e4_gaps.py` |
| **`"unreached"` as `route` also for `add` and `sub`** | no | the route stays | **nothing.** Now `e4_gaps.py` |

`e3_stops.py` ended with an error at three of these plants: its own twin looks for a line that I had changed. I don't count that as noticing.

**The programs keep all of these sentences today:** with nothing planted every test above passes.

**The judges** (E4-f): six breaches planted in `run.py` of the set, each noticed by `broken_off_test.py`: the stop line isn't judged; `stack guard` counts at any event; exit 2 alone is a refusal; the words count in any case; anywhere in a line; a whole record with another exit is a match.

**Calls that are handed over** (E4-a, older than the two patches): `a1_hand.py` passes with its 24 twins. I planted nothing of my own there.

**Resting on nothing that runs:** that a build *names* its limits, and what an unknown build does if it "breaks off without a word". These bind the reader of a result, not a program that a test could hold.
