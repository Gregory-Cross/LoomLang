# Edition 4, the final series

| Question | Verdict |
|---|---|
| **Can the series go onto the PC?** | **Yes.** Eight patches, one form, without `L`: [series](series), [INSTALL.md](INSTALL.md). Nothing is known to be open that Linux can close |
| Are all repairs in? | Yes, each read by a second reader. Three went in changed: two deliveries had faults of their own (table below) |
| Does a crash still pass for a refusal? | No, in none of the three judges. One rule on the page: **exit 2 is a refusal only if a line on standard error begins with `refused:`, `program:`, `document:` or `reader:`** ([JUDGES.md](JUDGES.md)) |
| Which page would be frozen? | EDITION.md with SHA-256 `a583288611b8ec70906c3166bd6a4a2fa5266d9be51dd8d8ce45f12b785c8131`. The outside reader of commit `a6aa3d1e` finds each changed sentence in [read/README.md](read/README.md) |

## Still open

1. **Windows: NOT RUN**, all of it. First to look at: the right texts of `a1_hand` and `a1_jumps` with the pinned compiler, since the check of drivers and calls is stricter again. INSTALL.md says what to do if one is refused.
2. **The owner:** the number of the source gate, and the freeze ([OWNER.md](OWNER.md)). Expect near 2,800, and 0 in scope. The last count, 2,803, was made before two small repairs of the evaluator's words; NOT RUN again.
3. **The decision that `L` goes needs a row in DECISIONS.md.** Its record isn't public, so the row can't be written here. The text stands in [DAY.md](DAY.md).
4. **Faults that no check sees**, each named on its page: arguments handed over wrongly, a yes before the first step, the wrong arm of a choice in compiled programs ([DRIVERS.md](DRIVERS.md)); the evaluator's limit of 8,000,000 digits, whose test needs hours. No program of ours is known to have one.
5. **The writer still prints programs for some malformed documents** (926 of 11,000 single changes); the image then refuses them. That is by design ([WRITER.md](WRITER.md)).

## What went in

| Repair | My verdict as second reader | In patch |
|---|---|---|
| `mend/1-older-division` | **PASS**. Seen: without it the older suite `b8` fails | 1 |
| `mend/last-series/2-and-3` | **PASS WITH ONE CHANGE** for the words at exit 2 | 4 |
| finding 4a | a rule in place of the list `BROKE`. The table of 18 comes out right in all three judges; where one is never asked, or claims less, E4-f now says so | 1 to 4 |
| `fix/3-seen` | **PASS**. Counted anew: the price of a product changed inside patch 3, the row didn't | 3 |
| tests for faults 4, 5, 6, 7, 11 | new: `a4_storage.py` lets every request for storage fail in turn; two starts in `a4_ends.py`. All five are seen now | 4 |
| the grown set | **ACCEPT.** 278 documents more, 843 in all. The five allowances are those of `dot/0556`. Two names were false and 121 sections wrong or no heading of the page: mended ([SET.md](SET.md)) | 2 |
| `e3-gaps.patch` | **ACCEPT**, unchanged | 8 |
| `dot/0549` against the series' own check | one check stays, that of the series. 0549 was right that it overlooked a refused payment; its own patch refuses right texts. The rule is in, with the tests of both | 5 |
| `dot/0557` | **NOT AS IT STANDS**: it breaks three kept tests and takes 8 frozen rows their offer. Written anew: only what crashed changes | 3 |
| the same for edition 3 | [e3-words.patch](e3-words.patch), applies to main as it is. If it goes in first, [3-after-e3-words.patch](3-after-e3-words.patch) takes the place of patch 3 | – |

**Found on the way, and mended:**
- Our evaluator ended like a crash on a document of more than 8,000,000 bytes, where the page wants a refusal. A new test of raw texts saw it.
- It also said a wrong command in the form of a refusal. An independent reader of my own changes saw it.
- A compiled program had the same exit and form of words for a refusal and for a fault of its own. Now only the first says `refused:`.
- `a1_compare` called a right record with a note beside it a difference.

**What nobody but its author has read:** the mends after that reader (the wrong command in `program.ml`, the last lines of `a1_compare.py`, three tests), this page, SERIES.md and the last words of INSTALL.md.

## The final series, from nothing (SOURCE)

| What | Result |
|---|---|
| INSTALL.md in PowerShell 7.4 on Linux | eight times `committed`, every test of each step passes, every name as in the table |
| the 13 older suites after patch 1, the only one that touches the evaluator | 13 of 13 |
| edition 4's set, plain and renamed | 1,686 of 1,686 each |
| the same, compiled | 2,492 match, 126 only reported, 730 refused as due, 12 no image, 12 incomplete, **0 different** |
| edition 3's set, plain and renamed; its new kept test | PASS; 0 failed |
| `plan_runs.py` whole | pass. It failed since patch 3 of the earlier series |
| all kept suites with images that run on Linux | exit 0 ([results/tests.txt](results/tests.txt)) |
| **2,183 fresh drawn starts**, evaluator against two others written from the page alone | 6,482 runs with each, **0 different** |
| **340 as compiled programs** | 1,002 runs, 0 different |
| Lean, ten checks | exit 0 each, 740 theorems |
| my own faults | 26 seen by kept tests; four of them passed at first and got a new test. One more isn't seen and changes no verdict: `refused:` beside exit 3 |
| the sources of the probe image | the digests fit, and they compile with OCaml 4.14 |
| the two long starts, evaluator alone | the digests that INSTALL names |
| filling FREEZE.md with stand-ins | no gap is left |

If the patch for image parts comes on top: [SERIES.md](SERIES.md), last section.

## NOT RUN

Windows, PowerShell 5.1, the pinned compiler, the launcher, the rows with a plan, the source gate, `check_pins.py` to its end, the probe image itself, the long starts as compiled programs, Python 3.14, speed.

Lessons: a rule on words binds our own programs too, so run each of them against it before it goes on the page: both places where our evaluator broke it came from others (a test of raw texts, a fresh reader), none from the author of the rule. And plant a fault in a mend that already passes everything: four of mine did.
New ideas: PROPOSED (1) the set's runner takes raw texts too, so that a stranger's program meets them without this repository (tests, next edition); (2) an offer with n leading blanks passes a number to a test image, so one image can fail at each step in turn (tests of images); (3) `tools/series.py` puts each repair into the patch where its file belongs, so no series needs a tail of mends (install pages); (4) an exit of its own for "wrong command" in every program that a judge starts (evaluator, launcher).
