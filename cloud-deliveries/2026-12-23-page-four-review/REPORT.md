# Independent review of the page of edition 4

Written 2026-12-23T22:49:31Z, after everything else here was pushed. Subject: `page/` of branch claude/cloud-2026-12-23-page-four at eb2b8a77.

| | Verdict |
|---|---|
| **The page** | **RETURN, for two sentences in E4-e.** The text for both is in [text/1-must.patch](text/1-must.patch). With it: PASS WITH NITS |
| **The seven operations** | **0 differences** in 31,626 runs, every byte, between the evaluator and one that I wrote from the page alone. 1,845 drawn starts end in a certified stop, and more than 11,000 events have a wrong kind |
| MEMBERS.md, DIVISION-PRICE.md, descriptor | PASS. The descriptor was read, not evaluated; the patches keep its digest right |
| Blind readers of the last wording | 16 of 16 whole records right |
| `owner/` | Q1, Q2 fair. Q3 leaves out two consequences. The proof in SHARPER-S.md is right |
| FREEZE.md | Three things are missing |

## The two sentences that must change

E4-e says of an incomplete run: "Its exit is neither 0 nor 2. No comparison counts an incomplete run, neither as agreement nor as a difference."

1. **The exit is untrue for the reference evaluator.** Without storage it can end with 2. The input page frozen with edition 3 says so, and I saw it happen.
2. **A wrong line would be excused.** An image that writes a wrong line and then meets a limit would never count as a difference. The comparer bound by edition 3 calls that an established mismatch.

Both are new rules, not clarifications. The other three of the five places (white space, `entry`, live sites) and the use of a value are clarifications. They agree with edition 3 and with the evaluator.

## Still open

- **Owner, with Q1 to Q3:** may the two sentences read as in `1-must.patch`? Lean yes.
- **Owner:** the sharper range of a division. I would take it before the freeze if evaluator, compiled side, test set and Lean text change in the same round. Else freeze without it.
- **Owner:** the short division at half its steps. Lean yes. 19 of the 508 documents change.
- **Owner should know:** the limit of 64 open brackets was a provisional limit of a tool and becomes a rule. And `review-of-prices` has a point about shifting 0 that nobody passed on. Lean on both: leave them.
- **Before the freeze:** somebody has to compare the last bytes with the reviewed ones; the check list must say how to get the frozen input page, since the patches change that file; the evaluator needs its last pins and both Windows images. I would doubt the last first.

## The text

All patches are against `page/` (`patch -p1` in the folder above it).

| | Changes |
|---|---|
| **must**, [1-must.patch](text/1-must.patch) | the two sentences |
| **should**, [2-should.patch](text/2-should.patch), after 1 | the x in ⟨0, x⟩ isn't formed either; γ doesn't count the steps of every row; "Neither E3 name" includes a4-pair, else it reads as an unknown profile; the written order of members still holds; how to get the frozen input page; the forms of `builtin_pool`, W and C, and of the entry; "one parent" was wrong for a root and silent on two rules with one body |
| **may**, [3-may.patch](text/3-may.patch), after 2 | live *sites*; "no two alike"; the members at `before-quote`; W in the certified stop, and what D is when all of it is 0; where the 64 comes from; which FREEZE.md; other limits have no fixed order; one empty cell in MEMBERS (its digest is moved with it) |
| [all-yes.patch](text/all-yes.patch), alone | all three, with the author's OWNER.patch and sharper-S.patch. Use this if the owner says yes to all but the short division; the author's patches don't apply after mine |

## What is here

[1-PAGE-ALONE.md](1-PAGE-ALONE.md): 23 doubts, pushed before anything else was opened. [2-7-PARTS.md](2-7-PARTS.md): the evidence for each part. `own/`: evaluator, drawn starts, checks, results. `readers/`: starts, records, doubts.

To repeat: `python3 -B own/draw.py 1 3000 > s.jsonl`, then `python3 -B own/compare.py EVALUATOR s.jsonl`.

## NOT RUN

- Any compiled program or image; Windows; the probe image; the 13 suites; `freeze.py`; `check_pins.py`.
- The author's `check.py`, `probe.py` and the others. I ran only `judge.py`: 0 of 1,016 runs differ from the stored digests, which is the author's evidence.
- The evaluator with 2(m+1) steps or with another order of names. The counts for Q1, Q2 and the short division come from my own evaluator.
- That a build's results don't depend on digits outside the ranges; a division without room for its buffer; a full memory at a chosen event.
- A check of the formulas in `descriptor.json` by program, and the list of older pages in E4-h beyond a look at DIVMOD and BITWISE.
- A blind reader for the text in my patches.

Lessons: a rule about *how to judge* a run can't be tested by comparing records, so read those sentences against the comparer that already exists; that is where both musts were, after 31,626 equal runs.
New ideas: PROPOSED (1) `own/members.py` reads a page's member tables and walks any record by them, so the test runner could use it for every later edition (tests); (2) each freeze list gets the point "compare the last bytes with the reviewed ones" (editions); (3) mark in a page's table of files which of them later work will change, with the Git name of the frozen bytes (pages); (4) the 305 documents of `own/reader.py` can fill point 8 of FREEZE.md (tests).
