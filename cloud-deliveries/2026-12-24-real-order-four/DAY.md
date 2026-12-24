# The day of the freeze

PROPOSED. Nobody goes on after a point that isn't met. Each row gets a note of what was seen, without names. The lines are for Windows PowerShell 5.1, in the clone `$REPO`, with `Py`, `$A`, `$P`, `$W`, `$N`, `$BASE` and `$WORK` as [INSTALL.md](INSTALL.md) sets them. Each line stands whole in a block below the table, so that no sign of the table gets into it.

**Who.** *Owner*: says yes or no. *Coordinator*: holds the cards, commits, pushes. *Writer*: the one lane that may write in the repository. *Reader*: somebody who wrote none of what is read and doesn't run the installation.

| | Who | What | What must be seen | Linux | How to go back |
|---|---|---|---|---|---|
| 1 | reader | reads what only its author has read: REPORT.md says what that is, and once the digests of the eight patches | a verdict with the digests | reading | nothing has happened yet |
| 2 | coordinator | looks up the record of the decision that `L` goes | its file name, for row 8 and for FREEZE.md. The page of this series has the SHA-256 `a34917ad720f6a7dc2c28fc35ec180ebc576fbc53275b8f19bf990c962f4e02d` | reading | nothing has happened yet |
| 3 | writer | INSTALL A to E, 0 and 1 | `30 OK`, `8 OK`; each step `committed`; no `RECORD NAME` | 5 min | "Back" in INSTALL. Nothing is pushed |
| 4 | writer | INSTALL 2 and 3 | `$BAD` is 0; two files in the last commit | 1 min, without builds and source gate | the same |
| 5 | owner | yes or no to the source gate's new number | the number stands in the answer | reading | the same |
| 6 | writer | INSTALL 4, the five tests first | every exit 0; each row without a whole command has its command and its last line in the note | 13 min, without the rows with a plan | the same. Stop at the first page fault |
| 7 | writer | INSTALL 5 to 7 | ten times exit 0; `committed sheet`; the last look as printed | 5 min | the same |
| 8 | coordinator | reads the rows of `docs/design/DECISIONS.md` that patch 6 brought: nineteen of 2026-12-23, and the row of 2026-12-22 on the division that now says it is replaced. The decision on `L` isn't among them, since its record isn't public: it needs a row too, in a commit of its own (its text stands below the table: block 8) | each names its record, and each record says what its row says. Only somebody who has the records can see that | reading | revert that commit |
| 9 | coordinator | **pushes all commits at once**, fast-forward only: block 9 | 0, and nothing | seconds | from here only forward: `git revert` and a new push. The bytes stay public |
| 10 | reader | compares the pushed bytes with the reviewed ones, in a fresh clone: block 10 | two files, or three with the row on `L`, and in them only sizes, digests and that row; and the seven of the run sheet. One other changed byte reopens the review | seconds | as in 9 |
| 11 | reader | edition 3 is untouched: block 11, and the four lines with `$E3` of INSTALL 3 once more | nothing; four times PASS | 10 s | as in 9 |
| 12 | coordinator | keeps the two folders with the images, each with its `build.json`, in two places | the digests of both copies are those in `run.py` | – | copy again |
| 13 | owner | **says yes to the freeze**, with the page's digest in the answer | the record exists and names the digest of EDITION.md in the commit of row 9 | reading | a no: main stays as it is, installed and not frozen |
| 14 | coordinator | fills FREEZE.md: block 14 | `written: ...`, then 0 | seconds | delete the file |
| 15 | reader | the six steps of "How one person checks it" in that file | each ends as it says, but `git status` prints one line, `?? compiler/m2/editions/E4/FREEZE.md`, since row 16 commits it | 1 min | delete the file |
| 16 | coordinator | commits FREEZE.md alone and pushes: block 16 | one file; 0 | seconds | **none. From this push on edition 4 is frozen** |

Block 8, after the row is put in with an editor that keeps UTF-8 without a mark and LF (not with `Set-Content` or `>`):

```powershell pc
git diff --stat; git diff --check                                     # one file, 1 insertion
git add docs/design/DECISIONS.md; git commit -q -m 'Enter the decision on L in the register'; $LASTEXITCODE      # 0
```

Block 9:

```powershell pc
git fetch -q origin main; git merge-base --is-ancestor FETCH_HEAD HEAD; $LASTEXITCODE      # 0. If 1, main has moved: don't push
git push origin HEAD:main; $LASTEXITCODE                              # last line 0. Never with --force
git fetch -q origin main; git diff --stat HEAD origin/main            # nothing
$COMMIT = git rev-parse HEAD; $COMMIT                                 # 40 characters: write them down, rows 10, 13 and 14 need them
```

Block 10. `$SEEN` is the last commit whose bytes a reader has passed: that of patch 8.

```powershell pc
git clone -q https://github.com/Gregory-Cross/LoomLang.git "$WORK/seen"; $LASTEXITCODE                 # 0
$SEEN = @(git -C "$WORK/seen" rev-list --reverse "$BASE..$COMMIT")[7]; $SEEN                        # 40 characters: patch 8 is the eighth commit
git -C "$WORK/seen" diff --stat $SEEN $COMMIT      # compiler/m2/development/stream_reference.py and reference/ocaml/run.py; with the row on L also docs/design/DECISIONS.md; and seven files in docs/start
git -C "$WORK/seen" diff $SEEN $COMMIT -- . ':!docs/start'      # only sizes, digests and that row
git -C "$WORK/seen" rev-parse --short=7 "${COMMIT}:docs/start"      # 58fd292: the run sheet as it was read
Whole $SEEN                                                           # C2880A603CB36F4200D414D32F986FDC44B198F8D4B1C947B7AB0494A77E551E: the bytes of all patches as they were read
```

Block 11:

```powershell pc
git rev-parse "${BASE}^{commit}" "${COMMIT}^{commit}"; git diff --stat "$BASE" "$COMMIT" -- :/compiler/m2/editions/E1 :/compiler/m2/editions/E2 :/compiler/m2/editions/E3      # twice 40 characters, then nothing
```

Block 14. The images are those of INSTALL 2 under the names that the script looks for. The records are files with answers of the owner. Give all on which the six points of FREEZE.md rest: the script can't notice a missing one.

```powershell pc
New-Item -ItemType Directory "$WORK/images" | Out-Null; Copy-Item -Recurse "$W/regular2" "$WORK/images/regular"; Copy-Item -Recurse "$W/probe2" "$WORK/images/probe"
$RECORDS = @((Read-Host 'paths of the records, with ; between them') -split ';' | ForEach-Object { $_.Trim().Trim('"') })
Py "$P/tools/fill_freeze.py" . $COMMIT "$WORK/images" "$P/FREEZE.md" compiler/m2/editions/E4/FREEZE.md @RECORDS; $LASTEXITCODE      # written: compiler/m2/editions/E4/FREEZE.md, then 0
Select-String -Path compiler/m2/editions/E4/FREEZE.md -Pattern '<<' -SimpleMatch                        # nothing
```

The script writes the file itself. With `>`, as the earlier page had it, PowerShell 5.1 would write UTF-16, and the frozen record would be no UTF-8 text. It stops at a gap, at an image that `run.py` doesn't name, and at a digest that doesn't fit.

Block 15, before step 5 of FREEZE.md:

```powershell pc
$IMAGES = "$WORK/images" -replace '\\', '/'; Test-Path "$IMAGES/regular/evaluator.exe", "$IMAGES/probe/evaluator.exe"      # twice True
```

Block 16:

```powershell pc
git add compiler/m2/editions/E4/FREEZE.md; git commit -q -m 'Freeze edition 4'; $LASTEXITCODE          # 0
git diff --stat HEAD~1                                                # one file
git push origin HEAD:main; $LASTEXITCODE                              # last line 0
```

Rows 1 and 2 can be done days before. Rows 3 to 9 belong into one sitting, since main must not move between them; if it does, stop. "Back" alone doesn't help then: its reverts lie beside the new main, so no fast-forward push is possible any more. Begin again at row 3 in a fresh clone of main, with a new `$WORK` and a new `$BASE`. Rows 13 to 16 belong to one day.

**The row on `L`**, for `docs/design/DECISIONS.md`, after "Zero shifted left", with the record's name in the last cell: `| **SOURCE · No `L` in a division.** The record of a division doesn't write down the smaller of the two widths, which stand beside it. `[decided]` See the Quote in MEMBERS of edition 4. | ... |`

**After the push**, in the team's own repository on main, where `git status --porcelain` prints nothing: `git pull --ff-only origin main`.

On Linux row 3 was rehearsed from the page in PowerShell 7 (REPORT.md). Rows 14 and 15 were played through by the delivery before this one, with stand-ins for images and record. The rest is NOT RUN.
