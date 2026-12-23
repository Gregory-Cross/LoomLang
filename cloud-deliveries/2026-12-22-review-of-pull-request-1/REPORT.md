# Review of pull request 1, the browser playground

**Verdict (PROPOSED): merge after small repairs.** The code is safe to take in, and its evaluator agrees with our reference everywhere I looked, on both profiles. The repairs A1 to A7 in [REPAIRS.md](REPAIRS.md) come first: texts that are out of date about `a3b-pair`, and a few faults of the page. The page for the owner is [MERGE.md](MERGE.md).

**Still open**
- **The head has moved.** Reviewed: 701ca3dd3d994e5a41907cac6b7246750c526706. Seen on GitHub at the end of the review: 7f205d8c0d6defe52f3741a748cfaa2a7f1fce3e. I did not open that commit.
- Three owner questions: a second evaluator to keep in step with the rules, the README's "no human wrote this version's code", and whether to add "and contributors" to LICENSE.
- Real gaps in our own rules, part 5 below.
- NOT RUN: Firefox, Safari, a screen reader, a real phone, the recorded Windows build, the contributor's 33 planted faults as they made them (they are not in the pull request).

## How it was run

SOURCE. I read every file of the pull request in full before running anything of it; it ran as user `nobody` with no network, no credentials in its environment and my clone hidden (`checks/box.sh`). The reference is commit 724fd4f12a90571677c37e7b324894c4d02a4260, built on Linux with OCaml 5.5.1 from the npm registry by my own script (`checks/build_ref.py`). It is not the recorded 5.5.2 image, but it reproduces the bound digests of all 13 suites.

## 1. Safety

SOURCE, by reading all lines and by test:
- No network call, storage, timer, `eval`, `innerHTML` or outside address. Every text of a document enters the page as text (`app.js` 6-11). The page asked for its own five files only.
- Hidden characters: none in the 12 files. There are 11 kinds of character outside ASCII, all visible signs such as ⟨ and →.
- `test/build_reference.py` imports our `run.py`, starts the given compiler and the evaluator it built, and writes only into the new folder named by `--out`. `test/compare.mjs` reads the repository, starts the given evaluator and prints. `test/edge-cases.mjs` is data. After a run of all three there was no new file besides their outputs.
- Hostile documents: markup, script, `__proto__`, `constructor` and the like in every string made no element, ran nothing and changed no answer.
- One weakness: U+202E in a name turns the rest of a line round, and 1234 reads 4321 (repair A4).
- Very large documents: 25 starts at the limits (100,000 places, 100,000 labels, 100,000 faults, 8,000,000 bytes, 60,000 levels) all agree with the reference. The page can be kept busy or run out of memory by a small endless program (A5). That harms only the reader's own tab. A subagent saw the tab crash at the sixth press; I saw the waiting time grow, not the crash.

## 2. The evaluator against the reference

SOURCE. `checks/compare.cjs` compares the outcome, the result, both sums, the whole report or the number of faults, and for every step its place, visit, activation, price, debit and both allowances. It also compares **the value of each step**, the rule or branch chosen and the possible sizes when work is refused, which the contributor's script does not.

| Starts | Documents | Runs | Differences |
|---|---:|---:|---:|
| My own, answers worked out from the pages first (`starts.cjs`) | 566 | 1,132 | 0 |
| At the limits and byte by byte (`large.cjs`) | 25 | 50 | 0 |
| One for each unnoticed fault (`unnoticed/`) | 12 | 24 | 0 |
| E3 files (200), byte-cases (38), suite `a3b` (8) | 246 | 492 | 0 |
| Random programs, four seeds (`random.cjs`) | 2,800 | 5,598 | 0 |

- These 7,296 runs hold about 140,000 steps. Two further random runs were CAPPED (the result is too long to print, or the reference took over 10 seconds) and count as nothing.
- The outcomes were of every kind: results, stops for work and for construction, scheduled stops, failures, reports and tool errors. For my own document faults I read both messages side by side: each start is refused for the reason it was made for.
- Two of my first predictions were wrong: I had selected a let under `linked-exact`. EDITION E3-d, `structural-selection`, decides; both evaluators were right. I corrected the starts.
- 30 faults planted in `loom.js` one at a time are all noticed (`checks/plants-output.tsv`). Two passed my first set; I then added starts for them.

INFERENCE. No difference remained, so there was no question of which side is wrong.

## 3. The claims

| Claim | Finding (SOURCE unless marked) |
|---|---|
| Agrees on all 172 `a3a-pair` files and 11 starts of `byte-cases.json` | True |
| `results.txt` | At the contributor's base 7bae139 their comparison gives this file byte for byte |
| `build-results.txt` | The same, except for the compiler's version |
| The reference has no `a3b-pair`; NOT RUN there | True then, out of date since 9485e68. With the reference in place all 28 files, the 27 trials and examples 15 to 17 agree |
| "all 12 suites" | Out of date, 13 now |
| On current `main` their script says the reference "refuses 2 of 28 files", and still NOT RUN | Misleading: these two (`Direct`, `ThroughLet`) are refused rightly, the other 26 run |
| No network requests; 17 examples, 14 and 3 | True. A subagent checked all 17 texts against their runs |
| Arrow keys step "except while you type in the document" | Too strong: also in the example list, where they do harm (A6) |
| Long values are shown shortened, "with a note" | Too strong: values get only "…", allowances and names are never shortened |
| "To the end" pauses after 100,000 steps | True, but also on a run that is already complete (A5) |
| 33 planted faults, "now each one is reported" | NOT RUN, they are not in the folder. My 30 are separate |

## 4. The page

Chromium 159, headless. The full list is in [PAGE.md](PAGE.md). A subagent ran those tests; I repeated the points below with `checks/page.cjs`.
- Good: all examples forward and back give the same view; no overflow at 320 and 375 px; wrong input gets a message and the page recovers; no exceptions.
- Confirmed by me: a new document can open at an old step; a file that is not UTF-8 is refused and then runs changed; arrows in the example list step the run; focus is lost at the last step; "To the end" stops short on a complete run; the endless doubling; U+202E.
- With the repairs made in a copy, all these points pass, and the evaluator still agrees on the 246 E3 and 566 own starts.

## 5. The 14 unclear places and 3 disagreements

Quotes, lines and proposed wording are in [NOTES.md](NOTES.md). A subagent read the pages; I opened the decisive lines for B, 1, 2, 3, 6, 7, 9, 11 and 13 again. ED is EDITION.md, PI is PROGRAM-INPUT.md.

| Item | Answer |
|---|---|
| A, `a3b-pair` missing | Answered now: PI 126, reference README 94 |
| B, activation of the entry | **Gap for the reference's records.** Pages count 0 (OWNERSHIP.md 11, CASES-USE-ONCE.md 9) or null then 1 (compiler/m1/runtime/INTERFACE.md 19, 43), for other things |
| C, line feed at the end | Partly: ED 11 means the image. No page says that the reference takes both |
| 1, white space | **Gap.** PI 18 is silent |
| 2, walk limits | Answered, but hidden: descriptor.json, `contract` 34 and 36. PI 68 ties the limits to a member that edition 3 forbids |
| 3, built-in declared twice | Answered: ED 104, "separately", so three |
| 4, label twice in `builtin_pool` | Partly: ED 13 counts paths, no word that a label may repeat |
| 5, values of a choice declared twice | Answered: ED 104 |
| 6, reserved names | Answered by PI 14, PI 56 and ED 15 together. That `entry` is free for a definition or a rule variable follows only from silence |
| 7, definition without parameters | **Gap.** ED 15 and 26 speak of calls only |
| 8, one site for both operands | Answered: ED 15, PI 118 |
| 9, size when work runs out | Partly: SUB.md 37 and 62 for sub. **Gap** for add and for the empty entry in the record |
| 10, faults in an analysis on `a3a-pair` | Answered: ED 106 |
| 11, printed form | Partly: CASES-TUPLE-CASE.md 33 has it, but ED 116 points to lines of an old file |
| 12, missing sources | **Gap in the pointers.** The three files are not in the repository and no page says where they are. The lines used are in descriptor.json |
| 13, schedule | Answered, but PI 25 is out of date against PI 18 and 137 and ED 120 |
| 14, calls in last position | Answered: ED 71, reference README 96 |

## 6. Faults that the E3 files don't notice

SOURCE. All twelve are confirmed: each passes the files the contributor names, and each is noticed by its own small start in `unnoticed/` (answers in `unnoticed/EXPECTED.tsv`, worked out from the pages, the same on the reference).
- A `get` that reads the field before passes all 200 E3 files. An observer that ignores the visit passes the 172 of `a3a-pair`; 5 files of `a3b-pair` notice it.
- The other ten pass all 200 files. Our new suite `a3b` notices the two about a pattern without a child, and none of the rest.

## 7. Names of values, and LICENSE

- SOURCE. The page shows no name of a value. The numbers in `Store` (`loom.js` 201-219) stay inside and count pool entries too. `compare.mjs` reads no such name either. INFERENCE: "value k" needs no change. If the page is ever to show it, it must count new values made by paid steps from 1, which `Store` does not do today.
- LICENSE is MIT, and the pull request adds no terms of its own. INFERENCE: no obstacle; the contributor keeps the copyright in their part. This is not legal advice.
- `README.md` 7 and `docs/about/HOW-IT-WAS-BUILT.md` 3 need a word about an outside contribution after a merge.

## Files

`MERGE.md`, `REPAIRS.md`, `PAGE.md`, `NOTES.md`, `unnoticed/`, `checks/` (each script says at its top how it is used; the inputs are made by the scripts). Two subagents: one for the page, one for the notes.

Lessons: compare the value of each step and the free choices, not only the prices, and plant faults before trusting a clean result: two of 30 passed 562 starts at first.
New ideas: PROPOSED: (1) add the twelve starts of `unnoticed/` to edition 3's files or to the suite `a3b`; (2) keep the random generator with a second evaluator as a cheap check for each change of the reference; (3) put the walk limits and the line numbers of old files that EDITION.md cites into the pages themselves.
