# Report: pull request 4 and four places of the page of edition 4

**Verdicts**

- **Page of edition 4: freeze it as it is, with a note beside it.** None of the four places changes an expected record or turns a match into a failure. In three the page, taken whole, already decides: whoever starts a compiled program brings the document into one line; a `memory guard` line from an evaluator is a difference; a jump of a definition to itself adds nothing to the depth. In the fourth, the byte that the refusal of a too long document names, the page decides nothing, and no judge may look at it. The text of the note is at the end of [POINTS.md](POINTS.md).
- **Pull request 4: merge after two small named changes**, neither in the program: one made-up profile name in a test script, which main has since given a meaning, and one sentence about line numbers. The evaluator gave every byte of the reference's record in every comparison. A friendly text to send on is in [PULL.md](PULL.md), section 6.

**Still open, for the owner**

1. Yes or no to the note beside the page (PROPOSED: `compiler/m2/editions/E4/QUESTIONS.md`).
2. Ask nnevess for the two changes, or merge now and let them follow. A merge commit keeps the author of all 41 commits.
3. Whether `e3_gaps.json` gets three more starts: more than eight open frames, more than 100 visits of one site, a record above three MiB. The frozen set of edition 3 and `e3_gaps.py` don't notice faults there; `contrib/second-set` does.

**What was run here**, on Linux, with pull request 4 merged into main `e2c7b8b8788e` in a scratch copy

- Both runs of the frozen set of edition 3 (`PASS`, `PASS, renamed`, 434 documents each), `e3_gaps.py` (118 of 118 starts), the second set (140 of 140), and all test scripts of the contributor. All pass but `refusals.py`, which reports 10 differences on main for the reason above and none with the change.
- An own comparison: 6,000 drawn programs, 35,988 runs on each evaluator, no difference ([draw.py](draw.py)).
- Twelve own planted faults: the contributor's `record.py` notices all twelve ([faults.py](faults.py)).
- The experiments behind the four places ([points.py](points.py)).

**NOT RUN:** compiled programs, Windows, the reference built with the pinned OCaml 5.5.2 (4.14.1 was used), the contributor's `build_reference.py` and what their report did by hand. No subagents were used: the parts were small enough to read and judge in one place.

**Faults of ours** that the pull request or this review brought up are listed in PULL.md, section 7. None is in the reference evaluator, a price or a stored record.

Lessons: a test that draws a "name nobody knows" from names that are planned next breaks when main catches up; take a name that no edition will ever have.
New ideas: PROPOSED: run each planted fault of an outside evaluator against our own sets too, not only against its author's tests; here that showed three things that the frozen set of edition 3 doesn't see (for `e3_gaps.json` and the set of edition 4).
