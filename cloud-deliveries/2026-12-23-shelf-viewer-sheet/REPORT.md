# Shelf, viewer and sheet, read by somebody else

Base: main at f2d9b0480f0deb57398248f51657434c8d57fa4d. First reader of Dot's 0408, 0409, 0411, 0412, 0414, 0417 and 0418, with 0413's status pages.

| Part | Verdict | The fault that counts | Correction |
|---|---|---|---|
| 1. Shelf (0408) | **PASS WITH NITS** | The runner's default image digest belongs to an old build, so the page's own command ends in `evaluator image mismatch` for everyone who builds today | `shelf/shelf.patch` |
| 2. Viewer (0417) | **RETURN** | A file that can't be read leaves the previous run on screen under the error message. Smallest: the bytes FF FE 0A | `viewer/viewer.patch` |
| 3. Sheet (0409, 0414) | **RETURN**, for one sentence | It doesn't say that `else` skips a number: `choose(4, option, 1:a, else:b)` gives option.0(empty), not b | `sheet/sheet.patch` |
| 4. Refusals in words (0418) | **PASS WITH NITS; wait** | `a1_bundle.py` calls `emit` before `prepare`, so `{"batch":"B"}` still ends in `KeyError: 'context'` | `writer/fix.patch` |
| 5a. Short record (0411) | **PASS WITH NITS** as a reversible code; don't adopt it as a short one | It is longer than the record on ordinary runs | `extra/0411.diff` |
| 5b. One loop (0412) | **RETURN** | Not closed: six questions are open, below | `extra/0412.diff` |

**Still open.** The viewer's correction needs a second reader. Two of the viewer's five examples need a new capture. 0412.diff holds choices, and those are the owner's. The page for the owner is `OWNER.md`.

## 1. Shelf
- SOURCE. Evaluator of main built here with OCaml 4.14.1 (`build.py`): the 18 staged files equal the pins of run.py. This is not the pinned Windows image.
- SOURCE. In a fresh clone the patch adds only `examples/`: 69 files, 360,019 bytes, equal to the delivered folder. A search found no email address or local path. The runner gave 26 of 26 MATCH, answer and price. A wrong frozen price planted in a copy gave MISMATCH.
- SOURCE. `shelf/five.py`: five inputs of mine for each of the 13 programs, through the shelf's runner. 64 finished; the answers agree with my own oracles and the prices with main's second evaluator (`playground/loom.js`). One, x⁴+1 modulo 2 and 3, hit the runner's five-second limit.
- SOURCE. `shelf/fuzz.py`, programs 08 to 13: 9,900 questions with sound or spoilt certificates. 3,361 were SHOWN and none of those claims is false by brute force. These ran on `playground/loom.js`; only the 65 above ran on the reference. With a falsified oracle the same script reports faults.
- SOURCE. The sentences on what an answer means are right on all 13 pages, with these exceptions, which the patch corrects:
  - Page 08 garbles why g has order n−1.
  - Program 12 rejects with 0, and 13 answers option.0 to a table of the wrong shape. The runner called both UNKNOWN; the README says a rejected witness is NOT_SHOWN.
  - Page 13 doesn't give the order of the table: the first coefficient changes fastest.
- SOURCE. G on page 12 is a good choice: its discriminant is 183², and it is reducible modulo every prime below 60.
- SOURCE. On Linux a visitor has no short way to an evaluator. `reference/ocaml/README.md` covers Windows. `playground/test/build_reference.py` says any OCaml will do, but stops on 4.14.1 at `List.find_index`.
- SOURCE. The second input of 12 writes 55.7 of the 67.1 million bytes the runner allows. A slightly larger polynomial ends as UNKNOWN.
- PROPOSED. Take off 07: it joins 04 and 06 and teaches nothing new. Missing: a program that ends in a failure, the third kind of ending beside result and stop.

## 2. Viewer
Details and the table of records: `viewer/NOTES.md`. Real headless Chromium; 323 real and 59 broken or hostile records.
- SOURCE. No name, string or broken record ran as code, loaded or sent anything. Every number shown agreed with the file. I repeated four cases in a browser run of my own.
- SOURCE. Misleading, and corrected in the patch:
  - the old run left on screen;
  - no warning when amounts contradict each other (debit changed to [7,7]);
  - "not recorded" in the balance table for lines that do record a balance;
  - names with direction marks shown reordered;
  - genuine refusals before entry called "unrecognised".
- SOURCE. What a person takes for proof: the line "No framing or basic continuity warnings". A result changed from 3 to 4 passes under it, also after the patch. The patch adds "This page would not notice a changed result."
- SOURCE. Not corrected: the examples "add" and "compare" carry the member `interned`, which edition 3 no longer has. The content policy allows inline script, so the use of text nodes is the only guard.
- SOURCE. Dark mode and a 360×740 screen are in order. By keyboard, focus was lost after choosing a step (corrected); it is still lost when Next or Previous becomes disabled.
- SOURCE. The one sentence was added after the run of all 382 records; four records were run again with it.

## 3. Sheet
Tasks and hidden tests were frozen before anybody wrote (`sheet/FROZEN.sha256`): product of numbers up to 2^64, majority, best run, sum of a nested value. Readers 1 and 2 were a larger model, reader 3 a smaller one; each had the sheet and the tasks alone.

| Reader | Product | Majority | Best run | Nested sum |
|---|---|---|---|---|
| 1 | 10/10 | 11/11 | 9/9 | 2/10 |
| 2 | 10/10 | 11/11 | 9/9 | 2/10 |
| 3 | 10/10 | 11/11 | 9/9 | 2/10 |

- SOURCE. Nine of twelve programs right at first try. All three wrote down the same wrong belief: that `else` takes a plain number.
- SOURCE. With one added sentence, two new readers (one of each model) had 10 of 10 on that task. They got that task alone, so the comparison isn't exact.
- SOURCE. I tested the sheet's rules on today's evaluator (get, length, sub, wrong kinds, binders, scope, choose as an operand) and found no false sentence. It is stricter than main in one place: main lets both operands of add name the same site.
- INFERENCE. The sheet gives no prices for compare, get, length or tuples; reader 1 noted that no program could be checked against its grant.
- One line of the sheet naming the files to submit was adapted to my tasks. Reader 3 also ran a text check for repeated site names, against the instructions; it ran no Loom.

## 4. Refusals in words
Details: `writer/NOTES.md`.
- SOURCE. No verdict and no byte changes: 2,422 starts of the repository and 13,058 damaged ones, both observers and both modes, real edition files. My own second comparison (`writer/mine.py`, 4,809 documents) gives one digest for both trees and another for a planted extra byte.
- SOURCE. 2,318 bare errors become words in my comparison. The sentences checked in the larger run are all true.
- SOURCE. Bare errors in prepare fall from 45 source lines to 20 in that corpus, nearly all about the shape of a site. The author's 506 places are cells of another corpus, which was NOT RUN here.
- PROPOSED. Wait. Nothing depends on it, and the words sit at the wrong door. Later, put one wrapper around both `emit` and `prepare`, with one table of site forms taken from the evaluator's own list.

## 5. Two definitions
Details: `extra/NOTES.md`.
- SOURCE, 0411. A second codec written from the text gives the author's bytes on 488 streams and restores each exactly. Not closed: for the start bytes `"\⏎"` (quote, backslash, line feed, quote) text and code differ; no accepted start is affected. All 462 streams up to 150 kB grow, 4.97 to 6.71 MB. I repeated this on 19 records: 19 grow.
- SOURCE, 0412. Prices, order and stops agree with nine programs derived by hand, at 1,688 grants. The definition leaves open:
  1. how sites and visits are counted: `for i<0 do i yield row` has two events at one site in one of the two schedules;
  2. which payment stands behind a result when the count is no number or zero;
  3. which of the two schedules holds: the same loop costs 1/1 or 3/1;
  4. how `last` without a seed is refused;
  5. when the row gets its number;
  6. the written form and the names it binds.

## NOT RUN
Windows and the pinned images; compiled programs; OCaml 5; Firefox, Safari, real phones and screen readers; the authors' own test scripts as evidence; the private and archived parts of the deliveries; 0410. `compiler/check_pins.py` ends INCOMPLETE on Linux with and without 0418, so it is no pass.

## Files
`build.py` evaluator · `shelf/` checks, results, patch · `viewer/` harness, notes, three pictures of the author's page, patch · `sheet/` tasks, judge, five readers, patch · `writer/` and `extra/` notes, checks, patches. The three `.patch` files for shelf, viewer and sheet and the two `.diff` files go on Dot's delivery folders with `patch -p1`; `writer/fix.patch` goes on the repository after Dot's own patch.
Work was split: three subagents tested the viewer, 0418 and 0411/0412, and I re-ran the decisive cases; five more were the sheet's readers.

Lessons: Easy tasks can't show a gap in a teaching sheet; a task that turns on something the sheet leaves unsaid found it at once, in all three readers.
New ideas: Ask every reader for a list of what they had to assume, since those lists named the gap before any test ran (sheets and cards); let the viewer compare a record with a fresh run in the playground, which would notice a changed result (viewer).
