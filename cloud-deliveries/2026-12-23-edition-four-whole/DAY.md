# The day of the freeze

PROPOSED. Nobody goes on after a point that isn't met. Each row gets a note of what was seen, without names. The lines are for Windows PowerShell 5.1, in the root of the repository, with `Py`, `$A`, `$P`, `$W`, `$N`, `$BASE` and `$WORK` as [INSTALL.md](INSTALL.md) sets them. Each line stands whole in a block below the table, so that no sign of the table gets into it.

**Who.** *Owner*: says yes or no. *Coordinator*: holds the cards, commits, pushes. *Writer*: the one lane that may write in the repository. *Reader*: somebody who wrote none of what is read and doesn't run the installation.

| | Who | What | What must be seen | Linux | How to go back |
|---|---|---|---|---|---|
| 1 | reader | reads what only its author has read: INSTALL, DAY and FREEZE, `a4_page.py`, the merged places that [SERIES.md](SERIES.md) lists, the last patches, and once the digests of all patches | a verdict with the digests | reading | nothing has happened yet |
| 2 | owner | answers questions 1 to 3 of [OWNER.md](OWNER.md) | each answer is in a record, and it names the digest of the page that the choice gives (table in [PAGES.md](PAGES.md)) | reading | another choice of `last` |
| 3 | writer | INSTALL 0 and 1 | the counts of `OK`; each step `committed`; no `RECORD NAME` left | 5 min | "Back" in INSTALL. Nothing is pushed |
| 4 | writer | INSTALL 2 and 3 | `$BAD` is 0; two files in the last commit | 1 min, without builds and source gate | the same |
| 5 | owner | yes or no to the source gate's new number | the number stands in the answer | reading | the same |
| 6 | writer | INSTALL 4, the five tests first | every exit 0; each row without a whole command has its command and its last line in the note | 13 min, without the rows with a plan | the same. Stop at the first page fault |
| 7 | writer | INSTALL 5 | ten times exit 0 | 5 min | the same |
| 8 | coordinator | reads the rows of `docs/design/DECISIONS.md` that patch 6 brought: nine of 2026-12-23, and the row of 2026-12-22 on the division that now says it is replaced. The five decisions on the operations and the answers of row 2 aren't among them: they need rows too | each names its record | reading | revert that commit |
| 9 | coordinator | **pushes all commits at once**, fast-forward only: block 9 | 0, and nothing | seconds | from here only forward: `git revert` and a new push. The bytes stay public |
| 10 | reader | compares the pushed bytes with the reviewed ones, in a fresh clone: block 10 | four files, and in them only names, rows and digests. One other changed byte reopens the review | seconds | as in 9 |
| 11 | reader | edition 3 is untouched: block 11, and the four lines with `$E3` of INSTALL 3 once more | nothing; four times PASS | 10 s | as in 9 |
| 12 | coordinator | keeps the two folders with the images, each with its `build.json`, in two places | the digests of both copies are those in `run.py` | – | copy again |
| 13 | owner | **says yes to the freeze**, with the page's digest in the answer | the record exists and names the digest of EDITION.md in the commit of row 9 | reading | a no: main stays as it is, installed and not frozen |
| 14 | coordinator | fills FREEZE.md: block 14 | `written: ...`, then 0 | seconds | delete the file |
| 15 | reader | the six steps of "How one person checks it" in that file | each ends as it says, but `git status` prints one line, `?? compiler/m2/editions/E4/FREEZE.md`, since row 16 commits it | 1 min | delete the file |
| 16 | coordinator | commits FREEZE.md alone and pushes: block 16 | one file; 0 | seconds | **none. From this push on edition 4 is frozen** |

Block 9:

```powershell pc
git push origin HEAD:main; $LASTEXITCODE                              # last line 0. Never with --force
git fetch -q origin main; git diff --stat HEAD origin/main            # nothing
$COMMIT = git rev-parse HEAD; $COMMIT                                 # 40 characters: write them down, rows 10, 13 and 14 need them
```

Block 10. `$SEEN` is the last commit whose bytes a reader has passed: that of the last patch of INSTALL 1, before the names of the records.

```powershell pc
git clone -q https://github.com/Gregory-Cross/LoomLang.git "$WORK/seen"; $LASTEXITCODE                 # 0
$SEEN = Read-Host 'commit of the last reviewed patch'
git -C "$WORK/seen" diff --stat $SEEN $COMMIT      # these four files: docs/design/DECISIONS.md, docs/design/DESIGN.md, compiler/m2/development/stream_reference.py, reference/ocaml/run.py
git -C "$WORK/seen" diff $SEEN $COMMIT             # in them only names of records, rows of decisions, sizes and digests
```

Block 11:

```powershell pc
git diff --stat $BASE $COMMIT -- compiler/m2/editions/E1 compiler/m2/editions/E2 compiler/m2/editions/E3      # nothing
```

Block 14. **First edit `$P/FREEZE.md`**, as UTF-8 without a mark at its start: in point 6 take out each point that the owner refused, add the answers on `L` and on zero shifted left, and delete the two sentences from "**If the owner refused" to "zero shifted left." The script stops if they are still there. The images are those of INSTALL 2 under the names that the script looks for. `RECORD` stands for the path of a file with an answer of the owner; there can be more than one.

```powershell pc
New-Item -ItemType Directory "$WORK/images" | Out-Null; Copy-Item -Recurse "$W/regular2" "$WORK/images/regular"; Copy-Item -Recurse "$W/probe2" "$WORK/images/probe"
$RECORDS = @((Read-Host 'paths of the records, with ; between them') -split ';' | ForEach-Object { $_.Trim().Trim('"') })
Py "$P/tools/fill_freeze.py" . $COMMIT "$WORK/images" "$P/FREEZE.md" compiler/m2/editions/E4/FREEZE.md @RECORDS; $LASTEXITCODE      # written: compiler/m2/editions/E4/FREEZE.md, then 0
Select-String -Path compiler/m2/editions/E4/FREEZE.md -Pattern '<<' -SimpleMatch                        # nothing
```

The script writes the file itself. With `>`, as the earlier page had it, PowerShell 5.1 would write UTF-16, and the frozen record would be no UTF-8 text. It stops at a gap, at an image that `run.py` doesn't name, and at a digest that doesn't fit.

Block 16:

```powershell pc
git add compiler/m2/editions/E4/FREEZE.md; git commit -q -m 'Freeze edition 4'; $LASTEXITCODE          # 0
git diff --stat HEAD~1                                                # one file
git push origin HEAD:main; $LASTEXITCODE                              # last line 0
```

Rows 1 and 2 can be done days before. Rows 3 to 9 belong into one sitting, since main must not move between them; if it does, take back all commits ("Back") and begin again at row 3 with a new `$WORK` and a new `$BASE`. Rows 13 to 16 belong to one day.

On Linux row 3 was rehearsed from the page in PowerShell 7 (REPORT.md). Rows 14 and 15 were played through by the delivery before this one, with stand-ins for images and record. The rest is NOT RUN.
