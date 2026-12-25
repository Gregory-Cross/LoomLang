# The last reader: one series, and what is good

| Part | Verdict |
|---|---|
| **last-fit** A, B, C (41 to 45, 51 to 56, 61 to 67) | **GO, unchanged.** No fault that would change a byte: nothing has to run again on the PC |
| **caps-read** (71 to 75) | **GO.** The theorems say what the pages say, of the programs on the shelf, and none is idle. One fault around them, in `run.py --cap`, mended in **76** |
| **ten-places 01 and 03** (81, 83) | **GO.** One sentence of 03 named a folder that only 02 brings; mended, so the rest stands without 02 |
| **ten-places 04**, QUESTIONS.md (84) | **GO with the text here, not as delivered.** 6, 11 and 12 said more than the page, as `dot/0712` found; so did 2, 3, 5, 9 and 13, and the head. dot's own patch is not taken: it blurs answers that the page decides |
| **the front pages** (91) | **GO.** Loom is finished in this form, with what is kept, and that no mathematical task was found that needs it |
| **two sentences on the evaluator in Rust** (92) | **GO.** What they now say was run |

**The series:** 29 steps on main `453d10caa73a59fa16b893730e28b30c877635e7`, put in by [join.py](join.py), which skips what is in already. The last tree is `4a7e74b1e09a48f2c4d35f3eb2e63fcfd08ca297`. On the PC only blocks for 71 to 92 are left: [INSTALL.md](INSTALL.md), about an hour.

## Still open

1. **For the owner: QUESTIONS.md.** The text differs from the one that got the conditional yes. And FREEZE.md asks for "a new record of the freeze, in a new file" for a note too: this series brings none.
2. **For the owner: the two sentences on the state of the project**, near the top of README.md (step 91).
3. **nnevess's yes** for the reading (02, number 82, kept apart; it applies after 81). Three of nnevess's starts stand in 83 under that name; whether that needs the same yes is the owner's to say. Step 81 names a file that only 82 brings; that does no harm.
4. **Windows and PowerShell: NOT RUN**, nor `check_pins.py` itself: on Linux 224 files had a stand-in.
5. **6 GB is just enough** for the judge of the shelf, as with last-fit.
6. PROPOSED, not made: a test that `run-note.py` takes the digest of the whole file. The code does; no test would notice if it didn't.

## The checks on the final tree

SOURCE, run here: Linux, four processors, 15 GB, Lean 4.34.0, OCaml 4.14.1, gcc 13.

| | Result |
|---|---|
| all proofs of the shelf built from nothing, caps included | 388 jobs, no warning, 707 s |
| `E4-shelf`, `checks/check.py` | **189 fingerprints, 0 moved; 333 files, 14,908 proofs** judged again, Lean's three axioms at most |
| `E4`, build and ten checks | all pass; 154 fingerprints, 76 files, 7,908 proofs |
| `E4-text`, `check.py --texts` | all pass: 22 pairs, 53 fingerprints, 0 moved |
| only the caps on top of a built last-fit, one thread | 156 s |
| **all 130 planted faults of `E4-shelf`, to the end of the list** | **130 of 130 as they should be**, among them the seven for the caps |
| form of all 439 rows in the six lists ([checks/forms.py](checks/forms.py)) | 0 faults; a short row in each list is seen, 6 of 6 |
| `idle.py` | 439 faults, 0 idle |
| `pins_linux.py` | 581 digests, **0 unknown**, 0 wrong; a planted one is seen |
| `run_note_test.py`, `linux_compile_test.py` | all right; all passed |
| `examples/run_test.py` | 0 wrong; seen to fail without step 76 |
| `e4_gaps.py` / `e3_gaps.py` with the evaluator in Rust / second set | 128 starts, 256 runs / 474 cases / 140 of 140, nothing failed |
| the commands of the visitor pages, typed | 761 as printed, 0 not |
| links with their headings | 525, 0 broken; a broken one is seen. In the four other changed pages 0 |
| the quotations in QUESTIONS.md, by script | 30 of 30 stand in their sources |
| `join.py`: from main, from last-fit, with B alone in, with all in | the same tree; 4 of 4 planted faults stop it |
| taking back 84, 91 or 71 to 76 alone | no conflict |

The proofs were built one step before the end: after that only pages, `run.py`, `run_test.py` and the notes of two scripts changed, no file of Lean. The planted faults ran on a tree with the final `run.py`. The commands of the visitor pages were typed before the last two sentences of 91, which hold no command.

**NOT RUN:** the planted faults of `E3`, `E3-shelf`, `E4` and `E4-text` (last-fit ran those of its parts, and no step from 71 on touches a file of theirs); the checks of `E3` and `E3-shelf`, which nothing touches; last-fit's list of 36 faults of A; `e4_gaps.py` with compiled programs; the playground.

## What no person has read

Everything in this series. All its readers were language models, I too. Above all: the rules for a file in B; the 29 assumptions of C, held against the page and the runtime; some 5,000 lines of proof for the caps, of which I and my reader left the inner files to Lean's kernel; the answers of QUESTIONS.md; and this report. That the Lean text says what the pages of the editions say is compared on many runs, not proved.

## Where things are

| Task | File |
|---|---|
| 1, 3, 4: what was read, what was mended or left | [1-READ.md](1-READ.md) |
| 2: the fourteen answers | [2-QUESTIONS.md](2-QUESTIONS.md), [questions-before.md](questions-before.md) |
| 5: the series | [series](series), [plan.json](plan.json) with messages and trees, [join.py](join.py) |
| 6: raw results, checks | [results](results), [checks](checks) |
| 7: the PC | [INSTALL.md](INSTALL.md) |

**Subagents:** three. One read last-fit, one caps-read, one looked for sentences out of date. The texts, the series and the verdicts are mine.

Written 2026-12-25T09:05:57Z.

Lessons: a reader who lacks a source makes an answer vague, and it looks like care: four of the answers that dot's check blurred are decided by files it didn't have or by a sentence next to the one it quoted. Weigh an objection against the source too, not only the text it objects to. And a check that compares "is it outside this folder?" breaks when it is started inside: run pins_linux.py from another folder.
New ideas: PROPOSED (1) keep checks/forms.py and run it first in each `--faults` (reference/lean) · (2) keep checks/part.py: one list of planted faults in N parts side by side, a third of the time (reference/lean/*/checks) · (3) check every quotation of a note against its sources by script, as here (compiler/m2/editions/E4) · (4) let a joining script see by itself what is in already, so that one page serves a PC in any state (join.py)
