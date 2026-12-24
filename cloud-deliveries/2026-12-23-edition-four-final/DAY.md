# The day of the freeze

PROPOSED. Nobody goes on after a point that isn't met. Each row gets a note of what was seen, without names.

**Who.** *Owner*: says yes or no. *Coordinator*: holds the cards, commits, pushes. *Writer*: the one lane that may write in the repository. *Second person*: somebody who wrote none of the patches and doesn't run the installation.

**How long.** The times are those of this run on Linux with four processors. **On Windows nobody has measured any of it**, so note the times there. "Reading" means that a person or an agent reads, and has no time here.

| | Who | What | Checked after it | Time on Linux | How to go back |
|---|---|---|---|---|---|
| 1 | second person | reads patches 13 and 14, which only their author has read, and `tools/` | a verdict with the digests of the two files | reading | nothing has happened yet |
| 2 | owner | yes or no to the sentences on judging (E4-e to E4-g, patches 10, 12, 13, 14), with [OWNER.md](OWNER.md) | the answer names the page's digest `46f376bb...`, and its record exists | reading | a no: the patch is made again, and row 1 again |
| 3 | writer | if the comparer for long runs is on main: fits the series (PLACES.md) | `nothing changed but line numbers and context`; each `LOOK` read | under a minute, and the conflicts | delete the folder `fitted` |
| 4 | writer | INSTALL 0, with the block for Windows | fourteen times OK; `check_pins.py` exit 0 | seconds | delete `P`, `W`, `N`, `M` |
| 5 | writer | INSTALL 1 to 14 | fourteen lines `committed`, with the names of the table | 1 minute | "Back" in INSTALL. Nothing is pushed |
| 6 | writer | INSTALL 15: builds, two digests, tests | `all good`; two files in the last commit | 1 minute, without the source gate | the same |
| 7 | owner | yes or no to the source gate's new number | the number stands in the answer | reading | the same |
| 8 | writer | INSTALL 16, the four tests first | every exit 0; each row "by hand" has its command and its last line in the note | about 5 minutes, three tests at a time, without the rows by hand | the same. Stop at the first page fault |
| 9 | coordinator | enters the five decisions, and the one of row 2, in `docs/design/DECISIONS.md` | each row names its record | reading | revert that commit |
| 10 | coordinator | **pushes all fifteen commits, and that of row 9, at once.** Fast-forward only | `git fetch origin main && git diff --exit-code HEAD origin/main` prints nothing | seconds | from here only forward: `git revert` in new commits and a new push. The bytes stay public |
| 11 | second person | compares the last bytes with the reviewed ones, in a fresh clone. REVIEWED is the commit of patch 14: `git diff --exit-code REVIEWED HEAD -- compiler/m2/editions/E4 reference/ocaml/src` | nothing is printed. One changed byte reopens the review | seconds | as in 10 |
| 12 | second person | edition 3 is untouched: step 2 of its FREEZE.md, and steps 4 and 5 with the new images | nothing printed; four times PASS | 10 seconds | as in 10 |
| 13 | coordinator | keeps the two folders with the images, each with its `build.json`, in two places | `sha256sum` of both copies agrees with `run.py` | – | copy again |
| 14 | owner | **says yes to the freeze**, with the digest of the page in the answer | the record exists and names the digest of EDITION.md in the commit of row 10 | reading | a no: main stays as it is, installed and not frozen |
| 15 | coordinator | `python tools/fill_freeze.py REPOSITORY COMMIT IMAGES FREEZE.md RECORD ... > compiler/m2/editions/E4/FREEZE.md` | exit 0; no `<<` in the file. The script stops at a gap, at a wrong image, and at a digest that doesn't fit | seconds | delete the file |
| 16 | second person | the six steps of "How one person checks it" in that file | each ends as it says | 1 minute | delete the file |
| 17 | coordinator | commits FREEZE.md alone and pushes | `git diff --stat HEAD~1` names one file | seconds | **none. From this push on edition 4 is frozen.** A mistake needs a new edition, or a new record with the owner's yes |

Rows 1 and 2 can be done days before. Rows 4 to 8 belong into one sitting, since main must not move between them; if it does, begin again at row 4 with a new `BASE`. Rows 14 to 17 belong to one day.

COMMIT in row 15 is the last commit of row 10. `compiler/m2/editions/freeze.py` knows only edition 3 and isn't needed. The script and the draft were tried here with stand-ins for images and record.

**What each earlier list had open**

| Point | State |
|---|---|
| a reader for patches 8 and 9 | done by the review of 2026-12-23 |
| a reader for patches 10, 11, 12 | done here, see REPORT.md |
| the digests inside the page fit the files beside it | seen here on the final tree |
| no mark PROPOSED on the page | seen here on the final tree |
| a reader for 13 and 14 | open, row 1 |
| anything on Windows | open, rows 4 to 8 |
