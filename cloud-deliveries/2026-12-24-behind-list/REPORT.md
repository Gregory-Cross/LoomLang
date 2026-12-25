# Behind the whole list: two deliveries, one series

| | Verdict |
|---|---|
| **A, a compiled run without its list of steps** (34 to 37) | **GO with named changes**, all made here: step 36, and the tool `same_text.py`. The ninth fault was a compiled Python file inside the patch; seven more were seen and mended. The PC must run block 3 of [INSTALL.md](INSTALL.md) first |
| **B, a yes proved from the bytes of the file** (38 to 42) | **GO with named changes, once the owner says yes**: the cure for documents that are too long (42), and another sentence for the public page. No theorem for any file is idle: shown in Lean |
| **The digests** (33) | the seven that `check_pins.py` doesn't know are the **whole list's own**, in `a1_once.py`. A and B bring none |

Either goes in without the other. The script: [behind.py](behind.py). For the owner, half a page and one question: [OWNER.md](OWNER.md).

## Still open

1. **For the owner: the question in [OWNER.md](OWNER.md).** A needs no further answer.
2. **Windows: NOT RUN**, all of it, nor PowerShell. `check_pins.py` itself neither: on Linux I ran its own accounting with stand-ins for files outside the repository.
3. **6 GB of free memory is just enough for B:** two programs hold 4.9 and 5.2 GB for themselves, one after the other. A has no such step.
4. **The sentence for the page is in no step.** It fits only when question 3 or 6 of the whole list got a yes. Nobody has read its last form.
5. **My own changes:** a subagent read step 36 and found a real fault of mine, mended since. Those last mends, step 42 and `behind.py` were read by nobody else.
6. If the PC changed one of the same files while it put the whole list in, that step says STOP and must be fitted. If it only mended `check_pins.py`, 33 is left out by itself.
7. No person has read the rules for a file (200 lines) against the page of edition 4.

## Where things are

| Task | File |
|---|---|
| 1, pushed before I opened either | [BEFORE.md](BEFORE.md) |
| 2 | [02-A.md](02-A.md) |
| 3 | [03-B.md](03-B.md) |
| 4 | [04-SENTENCE.md](04-SENTENCE.md), [the patch](owner/sentence.patch) |
| 5 | [behind.py](behind.py), [plan.json](plan.json) with the messages, [series](series) |
| 6 | below, [results/digests.txt](results/digests.txt) |
| 7 | [INSTALL.md](INSTALL.md) |
| scripts, raw results | [checks](checks), [tools](tools), [results](results) |

## The digests: how I know that they are all

SOURCE. `check_pins.py` reads every file of the repository that ends in `.py`, `.ml`, `.c`, `.h` and the like, and must be able to name each digest of 64 digits in it.

- **I ran that very accounting** ([pins_linux.py](checks/pins_linux.py)). On main before the whole list: 574 digests, 0 unknown. With the whole list: 7 unknown, all in `a1_once.py`; so it repeats the failure of the PC. With all ten steps: 581, **0 unknown**. A digest planted in a proof folder is found.
- **Beside it, by another way** ([digests.py](checks/digests.py)): of the 52 files that both deliveries change, 6 get new digests, and none of the six is code. They are fingerprints and start documents under `reference/lean`, which `check_pins.py` doesn't read; the checks of the proof folders do.
- No old digest of a changed file stands anywhere any more, with LF, with CRLF or as git's name.
- The seven are right: `a1_once.py --reference` compares them with the evaluator. With one digit changed it fails.

## What was run on the joined tree

SOURCE, Linux, four processors, 15 GB, Lean 4.34.0, gcc 13.3, clang 18.1. The tree with a yes to all is `68b983cbd3a1b612bc7b5ac26cf299e5c3e73422`.

| | Result |
|---|---|
| **the script**: four sets of the owner's answers, each with all, A, B, A then B, B then A | the same tree in every order; seven planted faults stop it |
| **A**: `run_note_test.py`, `linux_compile_test.py` | 109 checks, all right; all passed |
| planted faults, 16 of note-ready and 12 of mine | **28 of 28 seen**, the clean tree passes |
| six kept tests of the compiler, `a1_once.py --reference`, `same_text.py` | all pass; 13 profiles the same; a planted change is seen |
| the visitor pages | 741 as printed, 0 not |
| **B**, built from nothing | 687 s with two threads, no warning |
| `E4`, its ten checks | all pass: 76 files, 7,908 proofs, 895 documents beside the frozen records |
| `E4-shelf` | 296 files, 13,551 proofs, 181 statements, 0 moved |
| planted faults about files, and those that had gone idle | `E4` 10 of 10, shelf 6 of 6 |
| in and back again with git | the same tree as before |

**NOT RUN:** Windows, macOS. `a1_once`, `a1_offer`, `a4_ends` as builds, and `test_a1_import.py`: they need Windows. The checks of `E3` and `E3-shelf`, which no step touches. The other planted faults of the proof folders, some 270. note-ready's comparison of 444 programs: the folders under it are the same bytes. The proofs of 33 and 34 line by line. The steps one by one but for that they apply.

**Subagents:** two lay readers of the sentence, one reader of step 36. All language models; I checked what they said before I used it.

Written 2026-12-25T04:50:37Z.

Lessons: a patch made with `git add` can carry what a test run left behind; let the script that applies patches refuse files that no person wrote (`behind.py`, `look`). And put a list of fingerprints into a patch only after the program that writes it has ended: I once packed mine too early, and only comparing the two trees showed it.
New ideas: PROPOSED (1) run `pins_linux.py` in every cloud delivery before it is sealed, so that the PC no longer finds unknown digests first (compiler/check_pins.py, cards) · (2) let the judge take the shelf's files in two halves, so that 6 GB is comfortable (reference/lean/E3/checks/judge.py) · (3) move the one proof that needs 4.9 GB, `PrimeRead.lean`, out of the normal build into a check of its own (reference/lean/E4-shelf) · (4) `run.py --records` prints where in the file the visitor's numbers stand (examples)
