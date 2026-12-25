# Install

PROPOSED. For **Windows PowerShell 5.1; there all of it is NOT RUN.** On Linux it ran, see [REPORT.md](REPORT.md). It comes **after the whole list** (`claude/cloud-2026-12-24-whole-list`, `apply.py --yes all`). It takes the place of `text-theorem-seven`: don't apply that one's patches, 01 here has them.

| `series/` | Does | Needs |
|---|---|---|
| `01` | the folder `reference/lean/E4-text`, byte for byte as delivered by text-theorem-seven | |
| `02` | refuses the two kinds of text for which suppositions are false; the list of fingerprints may not be empty | 01 |
| `03` | `textcheck4` asks edition 4's reader, compares the programs, has tests | 02 |
| `04` | the README says what isn't covered | 03 |
| `05` | the judge is shared with `reference/lean/E3/checks`; three copies go | 04 **and the whole list** |
| `06` | one sentence on the front page | the whole list |

**Never 01 without 02.** 05 and 06 may be left out. No file outside `reference/lean/E4-text` changes but `README.md`, by 06.

**On main 24500252 without the whole list:** 01 to 04, then `main-alone/06-front-page.patch` instead of 05 and 06.

## Apply

One window, in this order. Behind `#` stands what must be seen; if something else is seen, stop. Never send the output of Git through `>` or a pipe into a file.

~~~powershell
$BRANCH = 'claude/cloud-2026-12-24-text-folder-read'
$DIR = 'cloud-deliveries/2026-12-24-text-folder-read'
$WORK = 'C:\LoomBuild\text'                                          # a new folder outside the repository, without spaces
$env:PYTHONUTF8 = '1'
New-Item -ItemType Directory $WORK | Out-Null
$REPO = (Get-Location).Path                                          # the root of the repository, on main, with the whole list in
git status --porcelain                                               # nothing
git fetch -q origin $BRANCH; $LASTEXITCODE                           # 0
git archive --format=zip -o "$WORK\d.zip" FETCH_HEAD $DIR; $LASTEXITCODE     # 0
Expand-Archive "$WORK\d.zip" "$WORK\d"
$P = "$WORK\d\cloud-deliveries\2026-12-24-text-folder-read"
git clone -q -c core.autocrlf=false --no-hardlinks $REPO "$WORK\after"; $LASTEXITCODE     # 0
cd "$WORK\after"
git switch -q -c text-theorem; $LASTEXITCODE                         # 0
Get-ChildItem "$P\series\*.patch" | Sort-Object Name | ForEach-Object { git am -q --keep-cr $_.FullName; $LASTEXITCODE }     # 0 six times
git diff --stat HEAD~6 -- compiler reference/lean/E3 reference/lean/E4 reference/lean/E4-shelf       # nothing
~~~

`git am` writes the committer that this clone is set to: look at `git log -1 --format=full` before a push, since a push makes it public.

## Build and check, with about 6 GB of free memory

Close what you can first: the peak is 5.6 GB, in one file. One Lean at a time: `LEAN_NUM_THREADS` = 1, and no other build beside it.

~~~powershell
cd "$WORK\after\reference\lean\E4-text"
$env:LEAN_NUM_THREADS = '1'
py -3 -B checks\texts.py                          # texts: 18, all as the compiler writes them
py -3 -B checks\check.py; $LASTEXITCODE           # see below, then 0
~~~

| Order | Must be seen | On Linux: time, most memory |
|---|---|---|
| 1 | `texts: 18, all as the compiler writes them` | 1 s |
| 2 | `build: passed in ..` | 2 min, 2.9 GB |
| 3 | `Text: kernel again: 23 files passed, from nothing; 2805 proofs, on Lean's three axioms at most` | 1 to 2 min, 2.8 GB |
| 4 | `fingerprints: 25 theorems, 0 moved or new` | |

**Stop here if less than 6 GB are free.** That is the theorem, and four texts. Nothing in the theorem hangs on the other fourteen. With 6 GB free go on:

~~~powershell
py -3 -B checks\check.py --texts; $LASTEXITCODE   # 0
~~~

| Order | Must be seen | On Linux |
|---|---|---|
| 5 | `tool: 22 pairs, each as it must be` | 20 s, with a C compiler step that Lean brings along |
| 6 | `build of the other texts: passed` | 2.5 min, **5.6 GB** in `Three` |
| 7 | `audit: passed`, and in the line of names `a choice that is declared twice` | 30 s, 1.9 GB |
| 8 | seven lines `kernel again: .. passed` | 6 min, **5.5 GB** in `Three` |
| 9 | `fingerprints: 53 theorems, 0 moved or new` | |

**If 5 names a text that isn't `accepted`, stop.** Don't build `Texts` by hand: `decide` then takes up to 14 GB before it fails. For the same reason leave `faults.py --texts` to a computer with more than 16 GB.

If Lean ends in 6 or 8 with no message, memory ran out: that is no finding about a proof. Free some, start the same command again; what is built stays.

## Take it over

~~~powershell
cd $REPO
git fetch -q "$WORK\after" text-theorem; $LASTEXITCODE               # 0
git merge --ff-only FETCH_HEAD; $LASTEXITCODE                        # 0
~~~

| It says | Do |
|---|---|
| `patch does not apply` in 01 to 04 | the folder exists already, or line ends were changed: a fresh clone |
| the same in 05 | the whole list isn't in: leave out 05 and 06 |
| the same in 06 | somebody changed that row of README.md: put the sentence in by hand |
| `No module named 'judge'` | 05 went in without the whole list: `git revert` it |
| a fingerprint moved | read the statement. Never write the list anew to make it quiet |

**Back:** before a push `git reset --keep` to the commit before; after it `git revert`, the last one first.
