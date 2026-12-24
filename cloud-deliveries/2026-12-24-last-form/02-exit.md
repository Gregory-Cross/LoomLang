# 2. The lines of mend/, one by one

SOURCE unless marked. Read on the tree with all nine patches; every run on Linux with GCC 13 and the stand-ins of `edition-four-final`.

**GO.** The lines do what the owner decided and nothing else. One test is added, the one that part A said was missing: [series/10-after-the-limit.patch](series/10-after-the-limit.patch), 16 lines more in two files, no line of A's or B's patches touched.

| Lines | Verdict |
|---|---|
| `a1_runtime.c`, `event_step`: in edition 4 the limit sets the state and no longer `controlled` | right. `prepare_stop` runs first and sets `controlled` for a stop ordered at `hold`; one ordered before the quote never gets here |
| `a1_runtime.c`, the end: the word `stack guard` | right, and in the right place: inside the last branch, so a fault, failed storage or failed output comes first. The comparison is one of pointers, so a start that orders a stop with the *text* `stack guard` can't reach it |
| `a1.h`, `WORDS.md`, `pins.json` | right |
| `child.c` | unchanged, as my list expected: it gives 3 and the words already |
| `a1_compare.py` | right. The conclusion was "incomplete" before too; only the false note "invalid capture" goes |
| `a4_ends.py`, `a4_ends.json`, `broken_off_test.py`, `a1_hand.py` | right. I made the kept digests of `calls` again from the evaluator: the same |
| page, E4-e "Exit" and "Limits", E4-f twice | right, and no other sentence of the page, MEMBERS, the README of the set or CONFORMANCE.md contradicts them |
| the page's sentence on other exits ("Nor does any exit other than 0 and 2, also where a refusal is due") | it stands in E4-f already, word for word as decided |

**Against my own list** ([01](01-list-before.md)): I had named CONFORMANCE.md and the counterparts of `plan_runs.py`, `e3_stops.py` and `a1_jumps.py` as files that change. They needn't: CONFORMANCE.md names no exit, and those tools run edition 3 images or read the record. Nothing on the list under "mustn't change" has changed.

## Planted changes of my own

| | Change | Seen by a kept test? |
|---|---|---|
| 1 | **the limit's name hides a failure of storage or output after its line** (the case that A calls unseen) | not by A's tests; **yes by patch 10**, in all 8 new runs |
| 2 | a stop ordered *before the quote* of just the call at the limit counts as the limit | yes: `a4_set` (`64-open-and-a-stop-before-one-more`) and `e3_gaps`. Not by `a4_ends` or `a1_hand` |
| 3 | the comparer no longer knows the new words | yes: `broken_off_test` |
| 4 | the comparer takes exit 3 with the new words without looking for the stop's line | **no.** It changes no verdict: the bytes are judged all the same. Only the side note "invalid capture" is missing for a stream that has no stop |
| 5 | the comparer takes the new words from an edition 3 image too | **no.** No verdict changes here either, again only the side note |

4 and 5 are left as they are: a kept test for a side note isn't worth a new line tonight.

## Found beside it, not mended

If our image writes the limit's line and then the output or the storage fails, `a1_compare.py` says "incomplete", which is right, but notes `invalid_capture` and "stop record" for an honest image. It knows only the line of the memory guard there (`interrupted`). This is so in edition 3 and in both forms of edition 4, so it isn't from this change. PROPOSED for later: let `interrupted` take both causes at a call.

## The new kept test

`a4_ends.py` gets two images of the start `calls`. In one the output closes once the limit's line is out, in the other the last line finds no storage. Both must end with exit 3, the first 129 of the 130 lines, and `record transport` or `record storage` as the reason. The digests of the 129 lines come from the evaluator's stream ([checks/make10.py](checks/make10.py)). The twin of both is planted change 1. `a4_ends` now says 17 starts, 90 runs, 11 twins. **I wrote these lines, so nobody else has read them.** They change a test and no program: whoever doesn't want them leaves patch 10 out, and nothing else moves.
