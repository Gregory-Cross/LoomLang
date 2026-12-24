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

- **Edition 3 is part of it.** The page is read together with edition 3's page and descriptor, which are frozen in `compiler/m2/editions/E3/FREEZE.md`, and with the bytes of `reference/ocaml/PROGRAM-INPUT.md` that were frozen there. `git cat-file blob c1f40aeb40467b6e77f950908966bce31647fa67` prints them.
- **Test set:** <<DOCUMENTS>> documents. Edition 3's set belongs to it for the 25 inherited rows.
- **Not part of it:** WORDS.md, which explains and states no rule; the Lean text in `reference/lean/E4`, which overrules nothing; and the pages in `docs/spec/evaluator` that the page names as the origin of a rule. They hold for a4-pair in nothing.

## What it means from now on

- **stays:** no byte of these changes on main. Another meaning or price is a new edition. Any other change, also a note, needs the owner's yes and a new record of the freeze, in a new file. This file never changes.
- **goes on:** later editions change these files. For edition 4 the bytes of the commit above count, and every later evaluator must still pass the test sets of editions 3 and 4.
- A program of edition 4 keeps its answer, price and record. If the page and the evaluator differ somewhere, stop and report it. Neither silently wins.
- Editions 1 to 3 are as before. No start of theirs changes.

## What it doesn't claim

- That compiled programs are correct or safe in memory. The compiled side of the seven operations isn't part of this freeze. Nor is it promised that a compiled program hands over a call in last place, or how deep its stack goes: the page only allows it.
- That a build forms numbers of every length. The evaluator's limit of 8,000,000 digits is its own and no rule.
- That the test set shows everything. What it can't show stands in its README.
- That a price measures time, that every program was tested, or that Loom is fully accepted.

## What it rests on

The owner's answers <<RECORDS>>. They cover six things.

1. The freeze itself.
2. The five decisions of 2026-12-23 on the operations: the steps of `and`, `or`, `xor`; the order quotient, remainder, tuple; a division without room; the range of a refused division; the steps of a short division.
3. The five rules of 2026-12-23 on how a run is judged (E4-e to E4-h): a program that crashes without a word has given no answer; what it wrote before it broke off must be the beginning of the right record; a compiled program at its limit on open calls has given no answer; a refusal must say that it is one, else the run doesn't count; where an older page disagrees with edition 4, edition 4 holds.
4. The prices of 2026-12-23: a long division is priced by one sweep a round, and neither a product nor a division computes a digit twice. This takes the place of the count that was decided on 2026-12-22.
5. The calls in last place, 2026-12-23: a compiled program may hand over a call of another definition; no promise about the stack; edition 3 stays as it is.
6. What the page says beyond these five rules, each accepted by name: a program without room for a line may say so in the record and has given no answer (E4-e); a whole right record with an exit other than 0 has given no answer (E4-f); so has every run with an exit other than 0 and 2, also where a refusal is due (E4-f); a compiled program at its limit on open calls takes neither exit 0 nor exit 2 (E4-e); a refusal of a document that the page admits is a difference (E4-f); a build that lacks an operation takes neither exit 0 nor exit 2 (E4-g). And the price row of zero shifted left, `shl.zero` (E4-b). And that the record of a division doesn't write down the smaller of its two widths, `L`. The form in which a program says that it refuses, a line on standard error that begins with `refused:` or one of three older words, stands in E4-e and rests on the fourth rule of point 3.

**Thanks** to nnevess, who wrote an evaluator of edition 3 from the pages alone and found places in them that can be read in two ways. Edition 4 settles them.

**No script can see who typed the owner's words.** What `compiler/m2/editions/E3/FREEZE.md` says about this holds here too.

## How one person checks it

In the root folder of a whole copy of the repository where `git status --porcelain` prints nothing. The lines are for Windows PowerShell 5.1. `$IMAGES` is the folder with `regular` and `probe`, with slashes and without spaces. Without the images steps 1 to 4 still work. On Linux write `python3` for `py -3` and `sha256sum` for `Get-FileHash`.

1. `git rev-parse <<COMMIT>>:compiler/m2/editions/E4/EDITION.md <<COMMIT>>:compiler/m2/editions/E4/tests` prints the two Git names of the table.
2. `git diff --exit-code <<COMMIT>> HEAD -- compiler/m2/editions/E4/EDITION.md compiler/m2/editions/E4/MEMBERS.md compiler/m2/editions/E4/DIVISION-PRICE.md compiler/m2/editions/E4/descriptor.json compiler/m2/editions/E4/checks.json compiler/m2/editions/E4/tests` prints nothing.
3. `Get-FileHash compiler/m2/editions/E4/MEMBERS.md, compiler/m2/editions/E4/DIVISION-PRICE.md, compiler/m2/editions/E4/descriptor.json, compiler/m2/editions/E3/EDITION.md | ForEach-Object Hash` prints the four digests that the page names, in capitals, and the digest in `compiler/m2/editions/E4/checks.json` is the third.
4. `py -3 -B compiler/m2/editions/E4/tests/run.py --check` prints `whole: <<DOCUMENTS>> documents, <<SMALL>> in the small set`.
5. `py -3 -B compiler/m2/editions/E4/tests/run.py --set large --cmd "$IMAGES/regular/evaluator.exe {key} {observer} program-stdin {bytes}"` ends with `Every run is a match`. So does the same with `probe` for `regular`, and each of the two with `--renamed` after `large`.
6. Step 7 of `compiler/m2/editions/E3/FREEZE.md`: its steps 4 and 5 with these two images and the two SHA-256 of the table above. After each later change of the evaluator: steps 5 and 6 with its images. If an end differs, that evaluator doesn't go in.

## The day of the freeze

The list is [DAY.md](DAY.md). This section and the first paragraph go when the script fills the gaps.
