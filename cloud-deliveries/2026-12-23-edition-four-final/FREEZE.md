# The freeze of edition 4

**PROPOSED · Draft. Nothing is frozen by it.** `<<NAME>>` is a gap that a script fills (`tools/fill_freeze.py`), never a hand. On the day of the freeze this paragraph and the section "The day of the freeze" go, and the rest is put at `compiler/m2/editions/E4/FREEZE.md`.

Edition 4 is frozen since <<TIME>>, with the bytes of commit `<<COMMIT>>`.

*Freeze*: from now on these bytes are the edition. *Git name*: the name that Git gives to the bytes of a file or folder. The SHA-256 of a folder is that of its list: for each file, in the order of the paths, its SHA-256, two spaces, its path in the folder and LF.

## What is frozen

| What | Path | SHA-256 | Git name | On main |
|---|---|---|---|---|
| page | `compiler/m2/editions/E4/EDITION.md` | <<PAGE_SHA>> | <<PAGE_GIT>> | stays |
| members of the records | `compiler/m2/editions/E4/MEMBERS.md` | <<MEMBERS_SHA>> | <<MEMBERS_GIT>> | stays |
| steps of a division | `compiler/m2/editions/E4/DIVISION-PRICE.md` | <<DIVISION_SHA>> | <<DIVISION_GIT>> | stays |
| descriptor | `compiler/m2/editions/E4/descriptor.json` | <<DESCRIPTOR_SHA>> | <<DESCRIPTOR_GIT>> | stays |
| digest of the descriptor, for the tools | `compiler/m2/editions/E4/checks.json` | <<CHECKS_SHA>> | <<CHECKS_GIT>> | stays |
| test set with its runner | `compiler/m2/editions/E4/tests` | <<TESTS_SHA>> | <<TESTS_GIT>> | stays |
| evaluator's sources | `reference/ocaml/src` | <<SOURCES_SHA>> | <<SOURCES_GIT>> | goes on |
| evaluator's build and suites | `reference/ocaml/run.py` | <<RUN_SHA>> | <<RUN_GIT>> | goes on |
| evaluator, regular image | `regular/evaluator.exe` | <<REGULAR_SHA>> | <<REGULAR_GIT>> | not in Git |
| evaluator, probe image | `probe/evaluator.exe` | <<PROBE_SHA>> | <<PROBE_GIT>> | not in Git |

- **Edition 3 is part of it.** The page is read together with edition 3's page and descriptor, which are frozen in `compiler/m2/editions/E3/FREEZE.md`, and with the bytes of `reference/ocaml/PROGRAM-INPUT.md` that were frozen there. `git show c1f40aeb40467b6e77f950908966bce31647fa67` prints them.
- **Test set:** <<DOCUMENTS>> documents. Edition 3's set belongs to it for the 25 inherited rows.
- **Not part of it:** WORDS.md, which explains and states no rule, and the pages in `docs/spec/evaluator` that the page names as the origin of a rule. They hold for a4-pair in nothing.

## What it means from now on

- **stays:** no byte of these changes on main. Another meaning or price is a new edition. Any other change, also a note, needs the owner's yes and a new record of the freeze, in a new file. This file never changes.
- **goes on:** later editions change these files. For edition 4 the bytes of the commit above count, and every later evaluator must still pass the test sets of editions 3 and 4.
- A program of edition 4 keeps its answer, price and record. If the page and the evaluator differ somewhere, stop and report it. Neither silently wins.
- Editions 1 to 3 are as before. No start of theirs changes.

## What it doesn't claim

- That compiled programs are correct or safe in memory. The compiled side of the seven operations isn't part of this freeze.
- That a build forms numbers of every length. The evaluator's limit of 8,000,000 digits is its own and no rule.
- That the test set shows everything. What it can't show stands in its README.
- That a price measures time, that every program was tested, or that Loom is fully accepted.

## What it rests on

The owner's answers <<RECORDS>>. They cover three things. The freeze itself. The five decisions of 2026-12-23: the steps of `and`, `or`, `xor`; the order quotient, remainder, tuple; a division without room; the range of a refused division; the steps of a short division. And the sentences of E4-e to E4-g on how a run that broke off is judged. **No script can see who typed the owner's words.** What `compiler/m2/editions/E3/FREEZE.md` says about this holds here too.

## How one person checks it

In the root folder of a whole copy of the repository where `git status --porcelain` prints nothing. IMAGES is the folder with `regular` and `probe`. Without the images steps 1 to 4 still work.

1. `git rev-parse <<COMMIT>>:compiler/m2/editions/E4/EDITION.md <<COMMIT>>:compiler/m2/editions/E4/tests` prints the two Git names of the table.
2. `git diff --exit-code <<COMMIT>> HEAD -- compiler/m2/editions/E4/EDITION.md compiler/m2/editions/E4/MEMBERS.md compiler/m2/editions/E4/DIVISION-PRICE.md compiler/m2/editions/E4/descriptor.json compiler/m2/editions/E4/checks.json compiler/m2/editions/E4/tests` prints nothing.
3. `sha256sum` of MEMBERS.md, DIVISION-PRICE.md, descriptor.json and edition 3's EDITION.md gives the digests that the page names, and the digest in `compiler/m2/editions/E4/checks.json` is that of the descriptor.
4. `python -B compiler/m2/editions/E4/tests/run.py --check` says that the set is whole.
5. `python -B compiler/m2/editions/E4/tests/run.py --set large --cmd "IMAGES/regular/evaluator.exe {key} {observer} program-stdin {bytes}"` ends with `Every run is a match`, and the same with the probe image, and both with `--renamed`.
6. Steps 4 and 5 of edition 3's FREEZE.md with these two images. After each later change of the evaluator: steps 5 and 6 with its images. If an end differs, that evaluator doesn't go in.

## The day of the freeze

The list is [DAY.md](DAY.md). This section and the first paragraph go when the script fills the gaps.
