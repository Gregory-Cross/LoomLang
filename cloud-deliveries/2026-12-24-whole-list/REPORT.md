# The whole list: report

**GO, with the owner's answers: 32 steps that need no yes, and nine questions.** Nothing in it clashes any more. The list: [LIST.md](LIST.md). How: [INSTALL.md](INSTALL.md). For the owner: [OWNER.md](OWNER.md). Why so: [02-DECISIONS.md](02-DECISIONS.md). It takes the place of one-list and of the seven later deliveries.

**Edition 4 was frozen while I worked** (main at `24500252`; I had begun on `e2c7b8b8`). The list goes on there without a change. The front page of main still calls edition 3 the newest: question 1 mends that.

| Question of the task | Verdict |
|---|---|
| Equations or inequalities | **24 alone.** It answers the other's example too, which is now its fourth input |
| Program 12 | **The old program stays**, with a better page and its third answer proved for both editions. No second program |
| Allowance of 13 | **three-for-math's formula.** Always smaller, by one factor |
| series/17 | **falls.** The judge of proof-check takes its place |
| Numbers | 21 colours, 22 circuits, 23 refutation, 24 inequalities, 25 never negative |
| The shelf | **ten programs to meet, by question; all 25 on a second page.** Twenty-five is the end |
| Letters | gone: questions have numbers, programs their own |

## Still open

1. **The owner's nine answers.**
2. **Windows: NOT RUN**, all of it. The largest part for the PC is step 29, the faster record: every image of editions 3 and 4 gets new bytes, all receipts must be made anew, and `check_pins.py` has the last word.
3. **No person has read any of it.** That holds for about 35,000 lines of proof, the judge, and all pages. My own part, read by nobody but me: `apply.py`, the shelf's two pages, `Older12.productRun`, the new page of 12 as joined.
4. The note for runs without a record (once-and-note 1) waits for the owner's answer and has to be fitted then.
5. No allowance is proved for 11, 12, 20 and 22 to 25.
6. Left as they are, though a visitor stumbled: "Nothing is proved in Loom" on the front page beside a list of proofs; the compiler trial there with 60 starts beside 895 on its own page.

## What the joining showed

None of these could be seen in one delivery alone.

- The judge's patch would have thrown out the check of theorems carried over to renamed programs. Both are in.
- The new list of `E4` statements didn't know 20 theorems of two other deliveries, so that check failed at my first run from nothing. One old fingerprint moved: `documentOfBytes_ok`. I read it: the same words, but the reader under it now ends, which is what step 30 is for.
- Two sessions gave a helper in the audit one name.
- **Two planted faults had gone idle:** another delivery's proof rests on the theorem that they weaken, so the faulty copy no longer built and said nothing. Mended, and noticed again.
- One file, the parabola, was in no patch. The check of all choices found it.

## What was run

SOURCE, Linux, four processors. Logs: [results](results).

| | Result |
|---|---|
| **every allowed choice**: 2113 | 878 states of 169 files, 3324 rows of the shelf, 24,319 links: 0 faults; five planted, all noticed |
| **the script**: six choices put in and compared file by file, ten faults | 16 of 16 |
| **shelf** | with all 64 `MATCH`, with none 30 |
| **pages** | with all and with none: 0 not as printed (counts in the logs; RUN.md is in each part). PROVE.md and PROVED.md: as they say |
| browser | nine parts, 0 differ, also on all 895 starts of edition 4; `edition4.mjs` and `alive.mjs` pass |
| step 29 | `a1_once.py`: nothing failed. The other kept tests of once-and-note: NOT RUN again here |
| compiler on Linux | its test passes with clang 18; three real programs, 12 of 12; the second writer 0 wrong, 20 of 20 slips |
| numbers, fractions, alive, run sheet | 2993, 1411, 7 runs, 259: 0 not |

**The proofs, from nothing, by the new check.** Four folders side by side, with other work beside them:

| Folder | Files, proofs | Time | Memory | Planted faults |
|---|---|---|---|---|
| `E3` | 36, 3115 | 290 s | 1.9 GB | 29 of 29 |
| `E4` | 65, 7038 | 662 s | 2.0 GB | 47 of 47 |
| `E3-shelf` | 129, 6658 | 848 s | 3.8 GB | 93 of 93 |
| `E4-shelf` | 276, 12,369 | 1230 s | 3.9 GB | 119 of 119 |

- Statements: 148, 140, 81 and 167 in the lists, 0 moved. The judge's own cases: 29 of 29.
- That is 20.5 minutes, so **split it**: build once in one new clone with four threads (8 minutes), then ask all four checks at once. That took **13.6 minutes** and is as good ([INSTALL.md](INSTALL.md)).
- The proofs are the same bytes for every answer of the owner's, so one run covers all choices.
- After these runs only planted faults in `check.py`, a sentence in a README and, for `E4`, the list changed; `E4` ran again after it.
- Single steps: 28 was run from nothing in `E4`, the last one everywhere. The steps between: NOT RUN one by one, but for that they apply.

**NOT RUN:** Windows, macOS, PowerShell; a person as visitor; the pinned compiler; choices other than all and none through the page check.

**Subagents:** two lay readers of the owner's page, one after the other; the second could answer all nine. One visitor on the joined pages: six mends taken, every prediction right. What they said I checked before I used it. All are language models.

Lessons: after joining, run every planted fault again and not only those of the new parts, since a new proof that rests on an old theorem can make that theorem's fault idle (E4-shelf `check.py`, 2 of 119).
New ideas: PROPOSED (1) shared pages with marks for each answer instead of patches with variants: every choice can be tried in three seconds (all lists; `apply.py`, `checks/choices.py`) · (2) let `check.py --faults` say "idle" when a fault that should build doesn't, and count that apart (reference/lean) · (3) one script that builds the four proof folders once and asks the four checks at the same time (reference/lean) · (4) a card for a new program names the shelf program that it would replace (cards) · (5) number questions, never letter them, in every delivery (cards)
