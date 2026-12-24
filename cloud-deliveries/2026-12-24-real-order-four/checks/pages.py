"""pages.py OLD-FOLDER NEW-FOLDER : INSTALL.md and DAY.md of last-lines-four in the real order. Every change is an old and a new text at one place, so this file is the list of my lines on the two pages."""
import sys
from pathlib import Path
A, B = map(Path, sys.argv[1:])
def cut(t, a, b):      # takes the piece from a up to (not with) b out of t
    assert t.count(a) == 1 and t.count(b) >= 1, (t.count(a), a); i = t.index(a); j = t.index(b, i); return t[:i] + t[j:], t[i:j]
def put(name, t, *pairs):
    for a, b in pairs:
        assert t.count(a) == 1, (name, t.count(a), a); t = t.replace(a, b)
    (B / name).write_bytes(t.encode())

t = (A / "INSTALL.md").read_bytes().decode()
# pieces that move into the one block for the window, word for word
t, py = cut(t, "if (-not $PYTHON)", "Py --version")
t, _ = cut(t, "$BRANCH = 'claude", "Py --version")
t, _ = cut(t, "git fetch -q origin $BRANCH", "Sums \"$P/$FORM\"")
t, names = cut(t, "function Names {", "Names     ")
t, reopen = cut(t, "If you open a new window later:", "**If the last line prints other names")
t, step = cut(t, "```powershell both\nfunction Step(", "```powershell both\nStep '1-evaluator'")
step = step[len("```powershell both\n"):step.rindex("```")]
sums = next(l for l in _.splitlines(True) if l.startswith("function Sums"))

WINDOW = r'''## The window

Paste this block first. **In every new window: paste it again**, with the same change if you changed its first line, and go on as the table below it says.

```powershell both
if (-not $ROOT) { $ROOT = 'C:\LoomBuild\e4' }                        # a new folder outside the team's repository: no blank in its path, at most 60 characters
$MAIN = 'c6ef29ca759246421c4fe2946d47aae9620f1528'
$BRANCH = 'claude/cloud-2026-12-24-real-order-four'
$DIR = 'cloud-deliveries/2026-12-24-real-order-four'
$FORM = 'series'
$REPO = "$ROOT/repo"; $PRE = "$ROOT/before"; $WORK = "$ROOT/four"; $P = "$ROOT/d/$DIR"
$W = "$WORK/w"; $N = "$WORK/n"; $M = "$WORK/m"; $TOOLS = $env:LOOM_OCAML_TOOLCHAIN
$env:PYTHONUTF8 = '1'                                                # for this window: some tests print letters that the Windows code page lacks, and would stop
$env:GIT_CONFIG_COUNT = '1'; $env:GIT_CONFIG_KEY_0 = 'core.autocrlf'; $env:GIT_CONFIG_VALUE_0 = 'false'      # for this window: else patch 1 writes CR LF and its step stops
$env:PYTHONDONTWRITEBYTECODE = '1'; $env:LEAN_NUM_THREADS = '1'
Remove-Item Env:GIT_AUTHOR_*, Env:GIT_COMMITTER_* -ErrorAction SilentlyContinue
''' + py + sums + names + r'''function Whole($Commit) { $X = (git ls-tree -r $Commit | Where-Object { $_ -cnotmatch 'reference/ocaml/run\.py$|development/stream_reference\.py$' }) -join "`n"; [BitConverter]::ToString([Security.Cryptography.SHA256]::Create().ComputeHash([Text.Encoding]::ASCII.GetBytes($X))) -replace '-' }      # one digest over every file but the two that hold digests of this PC
function Again($Folder) { $Old = 1; while (Test-Path "$Folder.old$Old") { $Old++ }; Rename-Item $Folder "$(Split-Path -Leaf $Folder).old$Old"; New-Item -ItemType Directory $Folder | Out-Null }
function Put($Kind) { foreach ($F in Get-ChildItem "$P/before/$Kind-*.patch" | Sort-Object Name) { git apply --index $F.FullName; if ($LASTEXITCODE) { throw "STOP at $($F.Name)" } } }
function Commit($Kind) { git commit -q -F "$P/before/$Kind.msg"; if ($LASTEXITCODE) { throw "STOP at the commit of $Kind" }; "committed $Kind $(git rev-parse --short=7 HEAD:reference/lean) $(git rev-parse --short=7 HEAD:docs/start) $(Names)" }
''' + step + r'''if (Test-Path "$ROOT/base.txt") { $BASE = Get-Content "$ROOT/base.txt" }
if (Test-Path $REPO) { Set-Location $REPO; git status --short; git log --oneline "$MAIN..HEAD" }      # the first time nothing. Later: what isn't committed, then the commits that are in
```

**If the window was lost, or the PC went off:** the last line of the block shows which commits are in. Lines with a letter at their start are the rest of a step that has no commit; `git reset -q --hard` takes them away, and leaves everything outside `$REPO` alone. Then:

| Lost in | Do this, and go on |
|---|---|
| A, B | delete `$ROOT`; from the first line of A |
| C, E, 1, 6 | the reset; with the first line whose commit isn't in |
| D | the reset; `Again $PRE`; from the first line of D |
| 0 | `Again $WORK`; from the first line of 0 |
| 2, or 3 before its commit | the reset; `Again $W; Again $N; Copy-Item -Recurse "$PRE/2-probe" "$W/main-probe"` (the same image); from the first line of 2 |
| 3 after its commit, 4 | `Again $N`; from the first line of 4 |
| 5, 7 | its first line |

`Again` gives a folder another name and makes a new empty one in its place.

## A. Clone and fetch

```powershell both
New-Item -ItemType Directory $ROOT, $PRE | Out-Null
git clone -q --branch main https://github.com/Gregory-Cross/LoomLang.git $REPO; Set-Location $REPO
git rev-parse HEAD                                                    # c6ef29ca759246421c4fe2946d47aae9620f1528. Another one: main has moved, stop
git fetch -q origin $BRANCH; $A = git rev-parse FETCH_HEAD; $A        # 40 characters
git archive --format=zip -o "$ROOT/d.zip" $A $DIR; $LASTEXITCODE      # 0
Py -m zipfile -e "$ROOT/d.zip" "$ROOT/d"; $LASTEXITCODE               # 0
Sums "$P/before"                                                      # 30 OK
Sums "$P/$FORM"                                                       # 8 OK
Names                                                                 # 8be06e3 1dc8510 beb58f4 bb9c1c3 45e621b
```

## B. Name and address for the commits

All commits become public, and a clone doesn't know the name and address of your team's repository. The first line shows what the last commits of main have; take one of these pairs. Paste the two questions one by one, and answer without quotes.

```powershell both
git log -5 --format='%an | %ae' | Sort-Object -Unique
```

```powershell ask
$WhoName = Read-Host 'Name for the commits'
```

```powershell ask
$WhoMail = Read-Host 'Address for the commits'
```

```powershell both
foreach ($Who in 'user', 'author', 'committer') { git config "$Who.name" $WhoName; git config "$Who.email" $WhoMail }      # nothing
git config user.useConfigOnly true; git config commit.gpgsign false   # nothing
foreach ($V in 'GIT_AUTHOR_IDENT', 'GIT_COMMITTER_IDENT') { git var $V; @(git log $MAIN --format='%ae%n%ce') -ccontains ((git var $V) -replace '^.*<(.*)>.*$', '$1') }      # twice your name and address, each followed by True. With False don't go on: do B again
```

## C. The shelf

```powershell both
'01', '02', '03', '05' | ForEach-Object { Put $_ }; git write-tree    # 83b67c04b6603b5fa468591e1ad50a55d9e33654
Commit 'shelf'                                                        # committed shelf eea7147 a036be5 8be06e3 1dc8510 beb58f4 bb9c1c3 45e621b
```

```powershell pc
Py compiler/check_pins.py | Out-Null; $LASTEXITCODE                   # 0
```

## D. The faster evaluator

Hold the build slot and the run slot. The old probe image comes first, since after the patches it can't be built any more.

```powershell pc
Py reference/ocaml/run.py build --toolchain $TOOLS --out "$PRE/0-probe" --probe; $LASTEXITCODE         # a path, then 0
```

```powershell both
Put '06'; git write-tree                                              # 46fdce8ae1e690ff4e0a686bc5b618a5ee02adad
```

**The first two builds must end with 1 this once**, since nobody has written down their digests yet. The second pair shows that the digests are right: never skip it.

```powershell pc
Py reference/ocaml/run.py build --toolchain $TOOLS --out "$PRE/1-regular"; $LASTEXITCODE               # built evaluator differs from the regular reference ..., then 1
Py reference/ocaml/run.py build --toolchain $TOOLS --out "$PRE/1-probe" --probe; $LASTEXITCODE         # built evaluator differs from the probe reference ..., then 1
Py "$P/tools/pin.py" "$PRE/1-regular" "$PRE/1-probe"                  # four lines: regular, probe, run.py, written
Py reference/ocaml/run.py build --toolchain $TOOLS --out "$PRE/2-regular"; $LASTEXITCODE               # a path, then 0
Py reference/ocaml/run.py build --toolchain $TOOLS --out "$PRE/2-probe" --probe; $LASTEXITCODE         # a path, then 0
Py compiler/check_pins.py | Out-Null; $LASTEXITCODE                   # 0
Py reference/ocaml/tools/source-gate/source_gate.py --sources "$PRE/2-probe" --base "$PRE/0-probe" --ocaml-root $TOOLS | Set-Content "$PRE/gate.json"; $LASTEXITCODE      # 0
Py -c "import json, sys; d = json.load(open(sys.argv[1])); print(d['in_scope_count'], d['open_item_count'])" "$PRE/gate.json"      # 0 2971
```

```powershell pc
$ER = "$PRE/2-regular/evaluator.exe"; $EP = "$PRE/2-probe/evaluator.exe"; $T3 = 'compiler/m2/editions/E3/tests/run.py'
$HR = (Get-FileHash $ER).Hash.ToLower(); $HP = (Get-FileHash $EP).Hash.ToLower()
Py -I reference/ocaml/tests/kept.py $ER | Select-Object -Last 1       # PASS
Py -I $T3 evaluator $ER $HR | Select-Object -Last 1                   # PASS
Py -I $T3 evaluator $ER $HR renamed | Select-Object -Last 1           # PASS, renamed
Py -I $T3 evaluator $EP $HP --probe | Select-Object -Last 1           # PASS, probe
Py -I $T3 evaluator $EP $HP --probe renamed | Select-Object -Last 1   # PASS, probe, renamed
$SUITES = (Py -c "import sys; sys.path.insert(0, 'reference/ocaml'); import run; print(*run.SUITES)") -split ' '; $SUITES.Count      # 13
foreach ($S in $SUITES) { foreach ($K in 'regular', 'probe') { Py reference/ocaml/run.py run --build "$PRE/2-$K" --out "$PRE/s-$K-$S" --suite $S | Out-Null; if ($LASTEXITCODE) { "FAILED $K $S" } } }      # nothing
Py contrib/second-set/run.py '--' $ER | Select-Object -Last 1         # PASS: 140 of 140 runs match, 140 in the set
(Py examples/run.py all --evaluator $ER | Select-String '\| MATCH$' -CaseSensitive).Count      # a NOTE that this wasn't tried on Windows, then 28
Push-Location contrib/second-set; Py test_runner.py; $LASTEXITCODE; Pop-Location               # Ran 15 tests, OK, 0
```

```powershell both
git add reference/ocaml/run.py compiler/m2/development/stream_reference.py; git status --short | Where-Object { $_ -cnotmatch '^[AM]  ' }      # nothing
Commit 'evaluator'                                                    # committed evaluator eea7147 6a8fb76 8be06e3 1dc8510 beb58f4 bb9c1c3 ef6cf1c
```

## E. The proofs

```powershell both
'07', '08', '09', '10', '11', '12', '13', '14' | ForEach-Object { Put $_ }; Commit 'proofs'              # committed proofs b895186 6a8fb76 8be06e3 1dc8510 beb58f4 bb9c1c3 ef6cf1c
Put 'more'; Commit 'more'                                             # committed more 8940013 6a8fb76 8be06e3 1dc8510 beb58f4 bb9c1c3 ef6cf1c
```

Lean needs the build slot and some minutes. It says `build: passed`, `kernel again: ... files passed` and the numbers named here.

```powershell both
Set-Location "$REPO/reference/lean/E3"
foreach ($C in 'quotes', 'pins', 'build', 'compare') { Py "checks/$C.py" *> "$PRE/lean-$C.txt"; "$C exit $LASTEXITCODE" }      # four times exit 0
Set-Location "$REPO/reference/lean/E3-shelf"
Py checks/check.py; $LASTEXITCODE                                     # among others: build: passed; four lines "is that of the theorems"; kernel again: 40 files passed; at last 0
Py checks/check.py --faults | Select-Object -Last 1                   # 21 of 21 faults noticed
Set-Location $REPO; git status --porcelain                            # nothing
```

'''
SHEET = r'''## 6. The run sheet

```powershell both
Put 'sheet'; Py docs/start/test_run_sheet.py | Select-Object -Last 1  # ... as expected, 0 not. 259 on Linux; on Windows about 243
Commit 'sheet'                                                        # committed sheet cec79bb 58fd292 07edb0d a2db4bd a4531a7 d90c98a 69f7669
```

```powershell pc
Py docs/start/run_sheet.py run docs/start/first.json "$WORK/sheet" "$W/regular2/evaluator.exe"; $LASTEXITCODE              # finished: ... "result": 7}, two fingerprints, 0
Py docs/start/run_sheet.py check "$WORK/sheet" "$W/regular2/evaluator.exe"; $LASTEXITCODE                                  # among others: It gives the same bytes. Then 0
```

The rest of the eleven checks can wait until after the push: [WINDOWS.md](../2026-12-24-two-last-readings/b/WINDOWS.md).

## 7. The last look before all is public

```powershell both
git status --porcelain; git rev-list --count "$MAIN..HEAD"            # 14
git log --format='%an | %ae | %cn | %ce' "$MAIN..HEAD" | Sort-Object -Unique                          # ONE line: your name and address from B, twice
git log -p "$MAIN..HEAD" | Select-String '[\w.+-]+@[\w-]+\.[\w.-]+' -AllMatches | ForEach-Object { $_.Matches } | ForEach-Object { $_.Value } | Sort-Object -Unique      # two lines: your address, and noreply@anthropic.com. Another one: don't push
git diff --stat $MAIN HEAD -- :/compiler/m2/editions/E1 :/compiler/m2/editions/E2 :/compiler/m2/editions/E3               # nothing
Whole HEAD                                                            # CB4685E9A62CA926B4ECC05B1220E870BEB577A226608FB31BAB04F2E2F91858: each of the 10,161 other files is byte for byte the rehearsed one
```

```powershell pc
Py compiler/check_pins.py | Out-Null; $LASTEXITCODE                   # 0
```

**Then push all commits at once**, by row 9 of [DAY.md](DAY.md).

'''
put("INSTALL.md", t,
 ("This page takes the place of the INSTALL.md of `edition-four-final`.", "This page takes the place of the INSTALL.md of `last-lines-four`, and of the install pages of `three-installs`, `two-last-readings` (a and b): it has the whole way in its real order."),
 ("**Eight patches, then one commit with the two images, which only the PC can make.** They fit main at `c6ef29ca` with the eleven commits of `claude/cloud-2026-12-23-three-installs` (all but 04, which main has), so the faster evaluator is in already.", "**Fourteen commits:** the shelf; the faster evaluator; the proofs; their further pins (sections C to E); the eight patches of edition 4 and one commit with its two images (0 to 5); the run sheet (6). They fit main at `c6ef29ca` and no other. The two pairs of images only the PC can make."),
 (" If it is on main already, take [3-after-e3-words.patch](3-after-e3-words.patch) in place of `3-compiler.patch`; the other seven stay, and the name of `machine` is `eeee351` until patch 3 is in.", ""),
 ("- Run every block in the root of the repository, in **one** PowerShell window, in this order.", "- **Before you begin the owner must have said yes** to the new folder `reference/lean/E3-shelf`, to the 2,971 rows of the source gate in D, and to sentence 3 of `EDITION.md` ([EXITS.md](EXITS.md); a no: [no-third](no-third/README.md)).\n- Everything happens in a clone of its own, `$REPO`. Nothing of yours changes and nothing is public before the push. Run every block there, in this order, in a PowerShell console (not the ISE)."),
 ("- Blocks marked `both` were run from this page on Linux, with PowerShell 7.4 set to hand over arguments as 5.1 does. Blocks marked `pc` are **NOT RUN** by anybody. **No block has run on PowerShell 5.1.**", "- Blocks marked `both` were run from this page on Linux, with PowerShell 7.4 set to hand over arguments as 5.1 does. Blocks marked `pc` need the pinned compiler: they were run there with stand-ins ([REPORT.md](REPORT.md)). **No block has run on Windows or on PowerShell 5.1.**"),
 ("## 0. Fetch and check\n", WINDOW + "## 0. Edition 4: check\n"),
 ("$BASE = git rev-parse HEAD; $BASE                                     # 40 characters. Write them down: \"Back\" needs them\n", "$BASE = git rev-parse HEAD; $BASE                                     # 40 characters. \"Back\" needs them\nSet-Content \"$ROOT/base.txt\" $BASE                                    # so that a new window knows it\n"),
 ("Stop. If the packages of `three-installs` aren't in yet, they come first. Else the series", "Stop. If sections C to E aren't in yet, they come first. Else the series"),
 ("$TOOLS = $env:LOOM_OCAML_TOOLCHAIN; Test-Path $TOOLS       ", "Test-Path $TOOLS       "),
 ("$W = \"$WORK/w\"; $N = \"$WORK/n\"; $M = \"$WORK/m\"; New-Item -ItemType Directory $W, $N |", "New-Item -ItemType Directory $W, $N |"),
 ("New-Item -ItemType Directory $WORK | Out-Null", "New-Item -ItemType Directory $WORK -Force | Out-Null"),
 ("$env:PYTHONUTF8 = '1'; Set-Location reference\\lean\\E4\n", "Set-Location \"$REPO/reference/lean/E4\"\n"),
 ("Expect **near 2,800 against the faster evaluator, and 0 in scope**: 2,803 with a copy of the tool for OCaml 5.3 on Linux, counted before two small repairs in the evaluator's words (`review-judges-four`), so the last digits can differ. The 561 of an earlier page counts something else.", "Expect **2,863 against the faster evaluator, and 0 in scope**: so counted twice on Linux by the tool of this repository with OCaml 5.5.2. The 2,803 and the 561 of earlier pages were counted in other ways."),
 ("lake env lean checks/Beside.lean; $LASTEXITCODE      # twice 0", "lake env lean checks/Beside.lean; $LASTEXITCODE      # twice 0. The second prints lists of names, and thirty of LoomE3.Pell as new: that is right"),
 ("Set-Location ..\\..\\..\n", "Set-Location $REPO\n"),
 ("- **In section 3 before the commit:** `git checkout HEAD -- reference/ocaml/run.py compiler/m2/development/stream_reference.py`.\n", ""),
 ("**Then push all commits at once**, by row 9 of [DAY.md](DAY.md).\n\n", SHEET),
 ("| | What | Linux | At the same time as |\n|---|---|---:|---|\n", "| | What | Linux | At the same time as |\n|---|---|---:|---|\n| 0 | sections A to E | A to D 2 min, E 8 min | nothing, but for Lean of E beside the tests of D |\n"),
 ("## Back\n\n", "## Back\n\n- **Before the push everything can go:** close the window and delete `$ROOT`. The rows below save what is done already.\n- **`STOP` or a wrong line in A to E, 2, 3 or 6:** do once what the table under \"The window\" says for this section. If it stops again, stop.\n"),
)
t = (A / "DAY.md").read_bytes().decode()
put("DAY.md", t,
 ("in the root of the repository, with `Py`, `$A`,", "in the clone `$REPO`, with `Py`,"),
 ("| 3 | writer | INSTALL 0 and 1 | `8 OK`; each step `committed`;", "| 3 | writer | INSTALL A to E, 0 and 1 | `30 OK`, `8 OK`; each step `committed`;"),
 ("| 7 | writer | INSTALL 5 | ten times exit 0 |", "| 7 | writer | INSTALL 5 to 7 | ten times exit 0; `committed sheet`; the last look as printed |"),
 ("| two files, or three with the row on `L`, and in them only sizes, digests and that row. One other changed byte reopens the review |", "| two files, or three with the row on `L`, and in them only sizes, digests and that row; and the seven of the run sheet. One other changed byte reopens the review |"),
 ("with the row on L also docs/design/DECISIONS.md\n", "with the row on L also docs/design/DECISIONS.md; and seven files in docs/start\n"),
 ("git -C \"$WORK/seen\" diff $SEEN $COMMIT             # in them only sizes, digests and that row\n", "git -C \"$WORK/seen\" diff $SEEN $COMMIT -- . ':!docs/start'      # only sizes, digests and that row\ngit -C \"$WORK/seen\" rev-parse --short=7 \"${COMMIT}:docs/start\"      # 58fd292: the run sheet as it was read\nWhole $SEEN                                                           # C2880A603CB36F4200D414D32F986FDC44B198F8D4B1C947B7AB0494A77E551E: the bytes of all patches as they were read\n"),
 ("On Linux row 3 was rehearsed", "**After the push**, in the team's own repository on main, where `git status --porcelain` prints nothing: `git pull --ff-only origin main`.\n\nOn Linux row 3 was rehearsed"),
)
