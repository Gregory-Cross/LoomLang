Nothing I found speaks against freezing the page with the SHA-256 `f7514f6f3b91c88a05c4272e160fa9e4676fe785ad1bd18631bfe9a24766274d`.

Written 2026-12-25T01:08Z on commit `e2c7b8b8788e181c22b5c64bac4867cfd2c03094`, still the head of main at that time. The digest is that of `compiler/m2/editions/E4/EDITION.md`, computed by the script that wrote this file. The other files that the page binds have the digests that the page names:

| File | SHA-256, computed |
|---|---|
| MEMBERS.md | `2c9dc07434fed3eef837f999719e2cc0a856a87ee6a36f8d074f9cba4a61f41c` |
| DIVISION-PRICE.md | `b037d68cc28232921b4eff1937ea87c1c7099efb8ccab8e71981be33b8570e46` |
| descriptor.json | `f710a34be9c0699142fc6ef76c5bbe5489d4e0761cda597ba5ef549be6b6fc59` |
| E3 EDITION.md | `08ea4aaf486853b8a4e36a6cd7ae3368d024aecf5dc5c1cbd48d43ba14ce98fc` |
| INPUT, from Git by its blob name | `628b74ef5163017e1dfdd6280a6304c9cb4bbc42dadf46cc1159d7c34cf4e4d3` |
| tests/SHA256SUMS | `0a681d84b911821461c73f33bf75b4cbf7c04ace1b1e81a289cb02fe1112ed18` |

**One thing the freeze must bring:** E4-f says that FREEZE.md beside the page names the frozen starts. That file isn't there yet.

This is the finding of one check. It is no approval of the freeze.

Everything here is SOURCE (run or read at that commit) unless it is marked otherwise.

## 1. The bytes

- Laid one by one on `9100b7f1`, the patches `series/1` to `series/10`, `page/11-page-words.patch` (all at `314deb4e`, with the digests of their SHA256SUMS) and `page/12-page-stops.patch` (at `87861dc5`) give the same Git trees as commits 1 to 12.
- Commit 13, `divq`: sound by reading. It lets in 64-bit `div` alone, with rax written out as for `mul`. Its test, three forms that match and nine that are refused, passes here.
- Commit 14, `a1_deep.py`: one word, the start in which a planted fault is tried. It is plausible. The run that shows its effect needs the pinned Windows compiler: NOT RUN.
- Between `9100b7f1` and the checked commit no byte differs in the folders of editions 1, 2 and 3, nor in the Lean text of edition 3.

## 2. From a clone, by the public instructions

**They work.** Details are in [run/RUNS.md](run/RUNS.md) and [lean/LEAN.md](lean/LEAN.md).

| What | Result |
|---|---|
| Evaluator on Ubuntu 24.04, OCaml 4.14.1 | builds in seconds |
| Set of edition 4, 895 documents, both observers | 1790 of 1790 match, and again with `--renamed` (888 documents got other names) |
| Texts that aren't JSON (`a4_texts.py`) | 128 of 128 |
| Tests of edition 3, plain and renamed | 868 of 868 each; the runner's own tests 168 of 168 |
| Frozen starts of editions 1 and 2 | 900 of 901. The one difference is added words on standard error; exit and record are the same |
| `docs/start` | `check_pages.py` 103 of 103, `test_run_sheet.py` 259 of 259, and 469 checks by hand |
| Kept tests that need no Windows | all that can run here pass; two only with stand-ins for Windows modules. The others are listed with their reasons, NOT RUN |
| Lean text of edition 4 | all nine checks pass; 66 of 66 planted faults noticed; only the axioms propext, Classical.choice and Quot.sound |

**Planted faults.** Ten in the evaluator, each noticed by both sets under both observers. One changed digest, one wrong number in `docs/start`, and nine more in the Lean text were noticed too. One consistent wrong record, sealed anew, was seen by the large set only: its document isn't in the small one.

**Where the instructions fail a visitor** ([run/VISITOR.md](run/VISITOR.md) has 18 places). The heaviest:
- The set's README calls `./evaluator` without saying where it comes from, and `reference/ocaml/README.md` never names edition 4 or `a4-pair`.
- No front page says that edition 4 exists. From the freeze on, "edition 3, the newest" and "not multiply" are wrong in README.md, SHEET.md, WRITE.md, MESSAGES.md and MODEL.md.
- `playground/test/build_reference.py`, `check_pins.py`, `profile_names.py --reference`, `test_a1_import.py` and the self-test of the source gate fail on Linux, and no page says so.
- The Lean README has no link for elan, no times, and doesn't say what a pass looks like. `faults.py` takes far longer than all the rest: I had it split over four processes.

## 3. The pages, read whole

**No sentence contradicts another in a way that changes a record, a price or an exit.**
- All 20 places that E4-a quotes from edition 3 stand there or in its contract word for word, line 102 included.
- The rows of the descriptor give the same R, p, T, γ, w and c as the page for all seven operations with x and y below 40, 11,200 pairs.
- S is exactly the set of constructions that occur, for widths up to 7 (`shl`: 5), but for the one exception that the page names. The same holds for `add` and `sub` up to width 8.
- The numbers in E4-b, E4-i, WORDS.md and the set's README that I recomputed are right (prices, 509, 895, 1054 keys, 300 and 1300 digits, prices above 2^64). So is the 885 in DESIGN.
- Every relative link in the pages of edition 4 resolves. Links in DECISIONS.md to files on a PC are dead for a visitor; they are older than edition 4.
- Undefined words: I found none that would stop somebody who has read the head of edition 3. "Judge" and "frame" are used without a definition; their sense is clear where they stand.

Two seams, both harmless, since either reading gives "incomplete" or "no match":
1. E4-e says of a run at a limit "so there is no whole projection". E4-f reckons with "even with a whole projection", for a program that writes everything and then fails.
2. A run that ends with exit 2 and a line `refused:` after it has written its own stop is "incomplete whatever its exit" by E4-e, and "a difference" by E4-f.

## 4. The two last patches

I held each new sentence against each kind of stop (before the quote, `hold`, `commit`, refusal for work and for construction, certified stop) and each limit (length, price, storage before and after FullHold, open calls, time).

- **Ordered stops, on the evaluator:** 64 of 64 checks hold ([stops/order.py](stops/order.py)). Among them: a stop at the Commit of the last event, of a call that no rule fits, and of the event that supplies the subject of an open analysis; a stop before the quote where the shift would be certified.
- **The build's own stops, on the runner of the set:** 60 runs written from the page ([stops/judge.py](stops/judge.py)), no verdict harsher than the page and no false match. A fault planted in the runner is noticed. In two cases the runner says "incomplete" where the page says "different":
  - `memory guard` at an event at which the start orders a stop at `hold`;
  - a whole right record with exit 2 and `refused:`.

  E4-f lets a judge claim less, and neither is a match.
- **The run that the letter allows and nobody wants:** a program that writes `memory guard` at its first event each time, with exit 0. It breaks no sentence on what a record may hold. It never counts as an answer, so nothing is won by it. I found no unwanted run that the letter would call a match.
- Real stops of a compiled program, by lack of storage or at the limit on open calls: NOT RUN, they need an image. A `memory guard` in place of a stop ordered before the quote: NOT RUN.

## 5. Prices

- **Seventy cases by hand,** ten for each operation, with exact payment, one work less and one construction less: 210 runs, 0 different ([prices/hand.py](prices/hand.py)). They hold zeros, equal widths, very unequal widths, and the steps at which p or a row changes.
- **Beyond that:** a model of the event written from the pages, compared with the evaluator in requested, deficits, phase and all fragments: 39,353 events, 0 different ([prices/check.py](prices/check.py)). A price wrong by 1 in one row gives 1900 and 2958 differences for the two rows tried.
- The Lean check compared a second table of its own with the Lean text: 34,336 lines, 0 different.
- Wrong kinds aren't in my model. The set covers them.

## 6. DECISIONS.md and DESIGN.md

They agree with the page. I read each new row and sentence against it: price of the long and the short division, no digit twice, R+1 steps, order of the three names, division without room, narrower S, calls in last place, the rules of judging, `shl.zero`, no `L`, the exit at the open calls, the program's own stop, and the third limit in edition 5. The owner records that they name aren't public: NOT VERIFIED.

## 7. What I would still change

**After the freeze it's too late for these** (page, MEMBERS, DIVISION, descriptor, test set). None is worth a delay.
1. E4-e: "so there is no whole projection" could be "so the record isn't whole, or it isn't vouched for". Seam 1 above.
2. E4-e: "whatever its exit" could add "and whatever stands on standard error". Seam 2 above.
3. The set's README: a link to `docs/start/RUN.md` for the evaluator; "split at line feeds only, read bytes", since one document has carriage returns inside; in `run_test.py` "about ten seconds" was 40 to 49 here.
4. The runner could judge the two cases of section 4 as strictly as the page.

PROPOSED: leave 1, 2 and 4. If the set is sealed anew for another reason, take 3 along. It can also be said in `reference/ocaml/README.md` at any time.

**These can be mended at any time:**
1. With the freeze: FREEZE.md. The public `freeze.py` has the paths of edition 3 built in, so it can't make or check that file for edition 4.
2. Soon after it: the front pages that call edition 3 the newest, and one line on edition 4 in `reference/ocaml/README.md`.
3. Lean, prose alone: "1001 programs" can't be derived (1332 documents, 1043 of them runs); "506 statements" is now 536; the four ways in which a run ends hold for programs that are let in, for Lean has a fifth, `malformed`; `bitwise_steps_enough` proves that the places suffice, not a digit-by-digit computation.
4. Lean, tests: only check 9 notices a wrong p in the price of `shl.natural`. One more document in `later.jsonl` would close that.
5. The scripts that fail on Linux: mend them or say so. And a list of which kept tests need what.
6. README.md: 15 programs on the shelf, not 14. `RECORD.md`: `publication` stands inside `fragments`.

## What wasn't run

Windows, macOS, OCaml 5, every image of the pinned compiler, `build.py --fresh` of the Lean text, elan's own download (its host is blocked here; the release came from GitHub), nesting of exactly 65 (64 is taken, 66 refused).

Lessons: Give a judge runs written from the page alone, each with the verdict that the page asks for: that tests late words about stops without any compiled program (stops/judge.py).
New ideas: PROPOSED: let `freeze.py` take the edition as an argument, so that a visitor can check the freeze of edition 4 as that of edition 3; keep `prices/model.py` beside the set as a short second source for one event.
