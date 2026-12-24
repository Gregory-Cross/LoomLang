# The day of the freeze

PROPOSED. Nobody goes on after a point that isn't met. Each row gets a note of what was seen, without names. The lines are for Windows PowerShell 5.1, in the root of the repository, with `Py`, `$A`, `$P`, `$W`, `$N`, `$BASE` and `$WORK` as [INSTALL.md](INSTALL.md) sets them. Each line stands whole in a block below the table, so that no sign of the table gets into it.

**Who.** *Owner*: says yes or no. *Coordinator*: holds the cards, commits, pushes. *Writer*: the one lane that may write in the repository. *Reader*: somebody who wrote none of what is read and doesn't run the installation.

| | Who | What | What must be seen | Linux | How to go back |
|---|---|---|---|---|---|
| 1 | owner | says whether the division, and the product, get other prices | an answer. **A yes makes rows 2 to 8 begin again on a new series** | reading | – |
| 2 | reader | reads what only its author has read: patches 15, 16 and 17, the one line in patch 5, and `tools/fill_freeze.py` | a verdict with the digests | reading | nothing has happened yet |
| 3 | owner | says yes or no to the four points that go beyond the five rules, in [OWNER.md](OWNER.md) | the answer names the page's digest `c29b5690...`, and its record exists | reading | a no: the patch is made again, and row 2 again |
| 4 | writer | adds the page's sentence on calls in last place, once its session has delivered and a reader has passed it | it applies after patch 17. The page then has a new digest, so row 3 names that one | seconds | `git revert` of its commit |
| 5 | writer | INSTALL 0 and 1 | `17 OK`; seventeen lines `committed` | 2 min | "Back" in INSTALL. Nothing is pushed |
| 6 | writer | INSTALL 2 and 3 | `$BAD` is 0; two files in the last commit | 1 min, without builds and source gate | the same |
| 7 | owner | yes or no to the source gate's new number | the number stands in the answer | reading | the same |
| 8 | writer | INSTALL 4, the four tests first | every exit 0; each row without a whole command has its command and its last line in the note | 12 min, without the rows with a plan | the same. Stop at the first page fault |
| 9 | coordinator | enters the decisions in `docs/design/DECISIONS.md`: five on the operations, five on judging, row 3, row 4 | each names its record | reading | revert that commit |
| 10 | coordinator | **pushes all commits at once**, fast-forward only: block 10 | 0, and nothing | seconds | from here only forward: `git revert` and a new push. The bytes stay public |
| 11 | reader | compares the pushed bytes with the reviewed ones, in a fresh clone: block 11 | nothing. One changed byte reopens the review | seconds | as in 10 |
| 12 | reader | edition 3 is untouched: block 12, and the four lines with `$E3` of INSTALL 3 once more | nothing; four times PASS | 10 s | as in 10 |
| 13 | coordinator | keeps the two folders with the images, each with its `build.json`, in two places | the digests of both copies are those in `run.py` | – | copy again |
| 14 | owner | **says yes to the freeze**, with the page's digest in the answer | the record exists and names the digest of EDITION.md in the commit of row 10 | reading | a no: main stays as it is, installed and not frozen |
| 15 | coordinator | fills FREEZE.md: block 15 | `written: ...`, then 0 | seconds | delete the file |
| 16 | reader | the six steps of "How one person checks it" in that file | each ends as it says | 1 min | delete the file |
| 17 | coordinator | commits FREEZE.md alone and pushes: block 17 | one file; 0 | seconds | **none. From this push on edition 4 is frozen** |

Block 10:

```powershell pc
git push origin HEAD:main; $LASTEXITCODE                              # last line 0. Never with --force
git fetch -q origin main; git diff --stat HEAD origin/main            # nothing
$COMMIT = git rev-parse HEAD; $COMMIT                                 # 40 characters: write them down, rows 11, 14 and 15 need them
```

Block 11. `$SEEN` is the last commit whose bytes a reader has passed: that of patch 17, or that of row 4.

```powershell pc
git clone -q https://github.com/Gregory-Cross/LoomLang.git "$WORK/seen"; $LASTEXITCODE                 # 0
$SEEN = Read-Host 'commit of the last reviewed patch'
git -C "$WORK/seen" diff --stat $SEEN $COMMIT -- compiler/m2/editions/E4 reference/ocaml/src          # nothing
```

Block 12:

```powershell pc
git diff --stat $BASE $COMMIT -- compiler/m2/editions/E1 compiler/m2/editions/E2 compiler/m2/editions/E3      # nothing
```

Block 15. The images are those of INSTALL 2 under the names that the script looks for. `RECORD` stands for the path of a file with an answer of the owner; there can be more than one.

```powershell pc
New-Item -ItemType Directory "$WORK/images" | Out-Null; Copy-Item -Recurse "$W/regular2" "$WORK/images/regular"; Copy-Item -Recurse "$W/probe2" "$WORK/images/probe"
$RECORDS = @(Read-Host 'path of the record')
Py "$P/tools/fill_freeze.py" . $COMMIT "$WORK/images" "$P/FREEZE.md" compiler/m2/editions/E4/FREEZE.md @RECORDS; $LASTEXITCODE      # written: compiler/m2/editions/E4/FREEZE.md, then 0
Select-String -Path compiler/m2/editions/E4/FREEZE.md -Pattern '<<' -SimpleMatch                        # nothing
```

The script writes the file itself. With `>`, as the earlier page had it, PowerShell 5.1 would write UTF-16, and the frozen record would be no UTF-8 text. It stops at a gap, at an image that `run.py` doesn't name, and at a digest that doesn't fit.

Block 17:

```powershell pc
git add compiler/m2/editions/E4/FREEZE.md; git commit -q -m 'Freeze edition 4'; $LASTEXITCODE          # 0
git diff --stat HEAD~1                                                # one file
git push origin HEAD:main; $LASTEXITCODE                              # last line 0
```

Rows 1 to 4 can be done days before. Rows 5 to 8 belong into one sitting, since main must not move between them; if it does, begin again at row 5 with a new `$BASE`. Rows 14 to 17 belong to one day.

This table was played through on Linux with stand-ins for images and record: rows 5, 15 and 16 (its steps 1 to 4), and "Back". The rest is NOT RUN.
