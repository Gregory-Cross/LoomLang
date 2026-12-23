# The freeze of edition 4

**PROPOSED · Draft, after the pattern of `compiler/m2/editions/E3/FREEZE.md`. Nothing is frozen by it.** `<<NAME>>` is a gap that a script fills, never a hand. With the freeze this paragraph goes, and so does the section "What must be ready before".

Edition 4 is frozen since <<TIME>>, with the bytes of commit `<<COMMIT>>`.

*Freeze*: from now on these bytes are the edition. *Git name*: the name that Git gives to the bytes of a file or folder. The SHA-256 of a folder is that of its list: for each file, in the order of the paths, its SHA-256, two spaces, its path in the folder and LF.

## What is frozen

| What | Path | SHA-256 | Git name | On main |
|---|---|---|---|---|
| page | `compiler/m2/editions/E4/EDITION.md` | <<PAGE_SHA>> | <<PAGE_GIT>> | stays |
| members of the records | `compiler/m2/editions/E4/MEMBERS.md` | <<MEMBERS_SHA>> | <<MEMBERS_GIT>> | stays |
| steps of a division | `compiler/m2/editions/E4/DIVISION-PRICE.md` | <<DIVISION_SHA>> | <<DIVISION_GIT>> | stays |
| descriptor | `compiler/m2/editions/E4/descriptor.json` | <<DESCRIPTOR_SHA>> | <<DESCRIPTOR_GIT>> | stays |
| test set with its programs | `compiler/m2/editions/E4/tests` | <<TESTS_SHA>> | <<TESTS_GIT>> | stays |
| evaluator's sources | `reference/ocaml/src` | <<SOURCES_SHA>> | <<SOURCES_GIT>> | goes on |
| evaluator's build and suites | `reference/ocaml/run.py` | <<RUN_SHA>> | <<RUN_GIT>> | goes on |
| evaluator, regular image | `regular/evaluator.exe` | <<REGULAR_SHA>> | <<REGULAR_GIT>> | not in Git |
| evaluator, probe image | `probe/evaluator.exe` | <<PROBE_SHA>> | <<PROBE_GIT>> | not in Git |

- **Edition 3 is part of it.** The page is read together with edition 3's page and descriptor, which are frozen in `compiler/m2/editions/E3/FREEZE.md`, and with the bytes of `reference/ocaml/PROGRAM-INPUT.md` that were frozen there. The page names the SHA-256 of all three.
- **Test set:** <<DOCUMENTS>> documents, seal <<SEAL>>. It was reviewed in <<REVIEW>>. Edition 3's set belongs to it for the 25 inherited rows.
- **Not part of it:** the pages in `docs/spec/evaluator` that the page names as the source of a rule. The page says that nothing has to be looked up there.

## What it means from now on

- **stays:** no byte of these changes on main. Another meaning or price is a new edition. Any other change, also a note, needs the owner's yes and a new record of the freeze, in a new file. This file never changes.
- **goes on:** later editions change these files. For edition 4 the bytes of the commit above count, and every later evaluator must still pass the test sets of editions 3 and 4 (step 6).
- A program of edition 4 keeps its answer, price and record. If the page and the evaluator differ somewhere, stop and report it. Neither silently wins.
- Editions 1 to 3 are as before. No start of theirs changes.

## What it doesn't claim

- That compiled programs are correct or safe in memory. The compiled side of the seven operations isn't part of this freeze.
- That a build forms numbers of every length. The evaluator's limit of 8,000,000 digits is its own and no rule.
- That there is a limit on live memory, on the evaluator's storage or on the size of a record or an answer.
- That a price measures time, that every program was tested, or that Loom is fully accepted.

## What it rests on

The owner's answers <<RECORDS>>. They cover: freeze, prices, steps of the bitwise operations (Q1), names of a division (Q2), a division without room (Q3), and that the image runs come later.

**No script can see who typed the owner's words.** What `compiler/m2/editions/E3/FREEZE.md` says about this holds here too.

## How one person checks it

In the root folder of a whole copy of the repository where `git status --porcelain` prints nothing. IMAGES is the folder with `regular` and `probe`. Without the images steps 1 to 3 still work. RECORDS are the files of the owner's answers.

1. `git rev-parse <<COMMIT>>:compiler/m2/editions/E4/EDITION.md <<COMMIT>>:compiler/m2/editions/E4/tests` prints the two Git names of the table.
2. `git diff --exit-code <<COMMIT>> HEAD -- compiler/m2/editions/E4/EDITION.md compiler/m2/editions/E4/MEMBERS.md compiler/m2/editions/E4/DIVISION-PRICE.md compiler/m2/editions/E4/descriptor.json compiler/m2/editions/E4/tests` prints nothing.
3. Steps 1 and 2 of edition 3's FREEZE.md. The digests that the page names for the files beside it and for edition 3 are those of the files.
4. `python -I -B compiler/m2/editions/freeze.py check compiler/m2/editions/E4/FREEZE.md --images IMAGES` ends with `AGREES`.
5. `python -I -B compiler/m2/editions/E4/tests/run.py evaluator IMAGES/regular/evaluator.exe <<REGULAR_SHA>>` ends with `PASS`, and the same with the probe image and ` --probe` with `PASS, probe`. The same two with ` renamed` at their end.
6. Steps 4 and 5 of edition 3's FREEZE.md with these images. After each later change of the evaluator: steps 5 and 6 with its two images. If an end differs, that evaluator doesn't go in.
7. `python -I -B compiler/m2/editions/freeze.py record compiler/m2/editions/E4/FREEZE.md RECORDS` ends with `AGREES`, for somebody who has the private records and logs. It prints the owner's words. Read them.

## What must be ready before

| | What | Stands |
|---|---|---|
| 1 | The owner's answers to Q1, Q2 and Q3, each with a row in `docs/design/DECISIONS.md`, and to the two further questions of `owner/OWNER.md`, which can't be put later | open |
| 2 | An independent review of the four files of the page | open. DIFFERENCES.md is made for it |
| 3 | `owner/OWNER.patch` applied, which takes the word PROPOSED and the marks (Q1) to (Q3) off the page | ready, if all answers are yes |
| 4 | The four files under `compiler/m2/editions/E4`. The patches of the compiled side put a place holder there, with another descriptor (`a33e986677d0…`). It has to give way, and `checks.json` there names the descriptor's digest | open |
| 5 | On main: the four patches of `claude/cloud-2026-12-23-seven-in-todays-evaluator` and `combined-final.patch` of `dot/0472-two-lines-of-the-larger-evaluator`. The latter moves pins, which have to be made again | open; both images on Windows NOT RUN |
| 6 | A decision on the 561 new rows in the open item of the source gate | open, SOURCE: that branch's report |
| 7 | The test set in the form of edition 3's `tests` (`set.json`, seal, `run.py` with `renamed`). There are 508 documents on `claude/cloud-2026-12-23-set-for-seven` and 20 more on `dot/0485-the-set-for-seven-mended`. Their quotes of the page are those of the draft and have to be fitted to this text | open |
| 8 | Documents that the set still lacks: a definition and a pattern variable called `entry`, white space before the document and between its tokens | `readers/starts/08.json` and `10.json` are three of them |
| 9 | `freeze.py` knows only edition 3: its paths, its eight rows, the words "DECIDED · Edition 3." and the points of the owner's answer | open. The table above has nine rows |
