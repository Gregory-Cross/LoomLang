# Installing edition 4

PROPOSED. Nothing here is installed. This page takes the place of the INSTALL.md of `last-lines-four`, and of the install pages of `three-installs`, `two-last-readings` (a and b): it has the whole way in its real order. For **Windows PowerShell 5.1**, one page, no Git Bash.

**Fourteen commits:** the shelf; the faster evaluator; the proofs; their further pins (sections C to E); the eight patches of edition 4 and one commit with its two images (0 to 5); the run sheet (6). They fit main at `c6ef29ca` and no other. The two pairs of images only the PC can make. There is one form only: the member `L` is gone. The patch [e3-words.patch](../2026-12-24-edition-four-final/e3-words.patch) isn't part of this page: patch 3 holds all of it. It is for main alone, if edition 4 waits.

- **Before you begin the owner must have said yes** to the new folder `reference/lean/E3-shelf`, to the 2,971 rows of the source gate in D, and to sentence 3 of `EDITION.md` ([EXITS.md](EXITS.md); a no: [no-third](no-third/README.md)).
- Everything happens in a clone of its own, `$REPO`. Nothing of yours changes and nothing is public before the push. Run every block there, in this order, in a PowerShell console (not the ISE). Paste one line, or one function, at a time.
- Behind `#` stands what must be seen. **If anything else is seen, stop** and go to "Back".
- Blocks marked `both` were run from this page on Linux, with PowerShell 7.4 set to hand over arguments as 5.1 does. Blocks marked `pc` need the pinned compiler: they were run there with stand-ins ([REPORT.md](REPORT.md)). **No block has run on Windows or on PowerShell 5.1.**
- Hold the build slot, the run slot and the memory cap as AGENTS.md says. Their tools aren't in the public repository, so their commands can't stand here.
- `Step` commits by itself. If the team's commit tool must do it, take the line `git commit` out of `Step` and call the tool there. Decide that before you start.
- Never send the output of Git through `>` or a pipe into a file: PowerShell 5.1 would change the bytes.
- **Push all commits together.** Between the first and the last the tree isn't consistent: two images have no pin yet.

## The window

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
if (-not $PYTHON) { $PYTHON = 'py.exe', '-3' }
function Py { $global:LASTEXITCODE = 99; $X = @($PYTHON | Select-Object -Skip 1) + '-B' + $args; & @($PYTHON)[0] @X }      # 99 stays if Python isn't found: else an old 0 would count as passed
function Sums($Folder) { Get-Content "$Folder/SHA256SUMS" | ForEach-Object { $H, $F = $_ -split '\s+', 2; if ((Get-FileHash "$Folder/$F" -Algorithm SHA256).Hash -ne $H) { "WRONG $F" } else { 'OK' } } | Group-Object | ForEach-Object { "$($_.Count) $($_.Name)" } }
function Names { ('compiler/m2/editions', 'compiler/m2/machine', 'compiler/m2/runtime', 'compiler/m2/integration', 'reference/ocaml/src' | ForEach-Object { git rev-parse --short=7 "HEAD:$_" }) -join ' ' }
function Whole($Commit) { $X = (git ls-tree -r $Commit | Where-Object { $_ -cnotmatch 'reference/ocaml/run\.py$|development/stream_reference\.py$' }) -join "`n"; [BitConverter]::ToString([Security.Cryptography.SHA256]::Create().ComputeHash([Text.Encoding]::ASCII.GetBytes($X))) -replace '-' }      # one digest over every file but the two that hold digests of this PC
function Again($Folder) { $Old = 1; while (Test-Path "$Folder.old$Old") { $Old++ }; Rename-Item $Folder "$(Split-Path -Leaf $Folder).old$Old"; New-Item -ItemType Directory $Folder | Out-Null }
function Put($Kind) { foreach ($F in Get-ChildItem "$P/before/$Kind-*.patch" | Sort-Object Name) { git apply --index $F.FullName; if ($LASTEXITCODE) { throw "STOP at $($F.Name)" } } }
function Commit($Kind) { git commit -q -F "$P/before/$Kind.msg"; if ($LASTEXITCODE) { throw "STOP at the commit of $Kind" }; "committed $Kind $(git rev-parse --short=7 HEAD:reference/lean) $(git rev-parse --short=7 HEAD:docs/start) $(Names)" }
function Step($Name, $Message, $Tests) {
  if (git status --porcelain) { "STOP: the tree isn't clean, $Name was not begun"; return }
  git apply --index "$P/$FORM/$Name.patch"; if ($LASTEXITCODE) { "STOP: $Name doesn't apply"; return }
  git diff --cached --check; if ($LASTEXITCODE) { "STOP: white space in $Name"; return }
  foreach ($Test in $Tests) { $Words = $Test -split ' '; Py @Words *> "$WORK/last.txt"; if ($LASTEXITCODE) { Get-Content "$WORK/last.txt" -Tail 5; "STOP before the commit of ${Name}: $Test"; return } }
  git commit -q -m $Message; if ($LASTEXITCODE) { "STOP before the commit of ${Name}: git commit"; return }; if (git status --porcelain) { "STOP: $Name IS committed, but the tree isn't clean"; return }
  "committed $Name $(Names)"
}
$D = 'compiler/m2/development'; $I = 'compiler/m2/integration'; $E4 = 'compiler/m2/editions/E4'
$SHAPES = 'choice_shapes', 'arm_shapes', 'call_shapes', 'rule_shapes', 'export_shapes', 'form_values' | ForEach-Object { "$D/$_.py" }
$OLDGATE = 'p2_gate', 'p2_receive', 'p2_receive_e3', 'p2_runs', 'p2_verify' | ForEach-Object { "$I/${_}_test.py" }
$GATE = @("$I/p2_e4_test.py") + $OLDGATE
$COMPARE = "$D/stream_compare_test.py", "$D/long_rows_test.py"
$WHOLE = "$D/plan_runs.py", "$D/writer_refusal.py"
$SET = "$E4/tests/run.py --check", "$E4/tests/run_test.py"
$PLAN = "$D/plan_runs.py trees", "$D/plan_runs.py kept"
$TABLES = "$D/a4_descriptor.py", "$D/a4_page.py"
if (Test-Path "$ROOT/base.txt") { $BASE = Get-Content "$ROOT/base.txt" }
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

## 0. Edition 4: check

```powershell both
Py --version                                                          # Python 3.12 or later: check_pins.py needs it
git status --porcelain                                                # nothing
$BASE = git rev-parse HEAD; $BASE                                     # 40 characters. "Back" needs them
Set-Content "$ROOT/base.txt" $BASE                                    # so that a new window knows it
New-Item -ItemType Directory $WORK -Force | Out-Null
Sums "$P/$FORM"                                                       # 8 OK
Names                                                                 # 8be06e3 1dc8510 beb58f4 bb9c1c3 ef6cf1c
```

**If the last line prints other names, main isn't the one that the patches fit.** Stop. If sections C to E aren't in yet, they come first. Else the series has to be fitted: whoever does it runs the tests of each step on the fitted series, not only at the end. In the fit before this one a patch applied without a conflict, and its own test failed.

**Before the first patch.** A second clone keeps the old main, since the tree can't make these things any more once patch 1 is in.

```powershell pc
Test-Path $TOOLS                                          # True. The path must have no space
New-Item -ItemType Directory $W, $N | Out-Null
git clone -q . $M; git -C $M checkout -q $BASE; $LASTEXITCODE                                  # 0
Py compiler/check_pins.py; $LASTEXITCODE                                                       # last line 0. If not, it isn't the patches: stop
Py reference/ocaml/run.py build --toolchain $TOOLS --out "$W/main-probe" --probe; $LASTEXITCODE        # last line 0. The source gate compares with it
Py compiler/m2/development/test_a1_import.py; $LASTEXITCODE                                    # last line 0
```

## 1. The patches

```powershell both
Step '1-evaluator' 'Teach the reference evaluator the seven operations of a4-pair, at the prices of edition 4' ($COMPARE + $PLAN)
Step '2-edition' 'Add edition 4: its page, members, division, descriptor and test set' ($SET + $PLAN + $SHAPES)
Step '3-compiler' 'Let compiled programs of a4-pair do the seven operations' ($WHOLE + $TABLES + $SHAPES + $COMPARE + $OLDGATE)
Step '4-judges' 'Teach the comparers, the long rows and the gate to judge edition 4 as its page does' ($COMPARE + $GATE + "$D/broken_off_test.py")
Step '5-last-place' 'Let a compiled program of a4-pair hand over a call of another definition in last place' ($SET + $WHOLE + $TABLES + $SHAPES + $COMPARE + $GATE + "$D/broken_off_test.py")
Step '6-design' 'Enter the decisions on edition 4 in the design and the register'
Step '7-lean' 'Add the Lean text of edition 4'
Step '8-old-gaps' 'Add a kept test of edition 3 for what its frozen set cannot see'
```

Each `Step` must print `committed`, its patch and the five names of its table, and no line `STOP`. The window doesn't stop by itself after a `STOP`: paste the next `Step` only when the one before it printed `committed`.

| After patch | `editions` | `machine` | `runtime` | `integration` | `src` |
|---|---|---|---|---|---|
| `1-evaluator` | `8be06e3` | `1dc8510` | `beb58f4` | `bb9c1c3` | `69f7669` |
| `2-edition` | `b0f96aa` | `1dc8510` | `beb58f4` | `bb9c1c3` | `69f7669` |
| `3-compiler` | `b0f96aa` | `0691adc` | `f44a889` | `2f95dd3` | `69f7669` |
| `4-judges` | `b0f96aa` | `fce6078` | `f44a889` | `d90c98a` | `69f7669` |
| `5-last-place` | `07edb0d` | `a2db4bd` | `a4531a7` | `d90c98a` | `69f7669` |
| `6-design` | `07edb0d` | `a2db4bd` | `a4531a7` | `d90c98a` | `69f7669` |
| `7-lean` | `07edb0d` | `a2db4bd` | `a4531a7` | `d90c98a` | `69f7669` |
| `8-old-gaps` | `07edb0d` | `a2db4bd` | `a4531a7` | `d90c98a` | `69f7669` |

These are the names that Git gives to the folders `editions`, `machine`, `runtime` and `integration` of `compiler/m2` and to `reference/ocaml/src`. No digest of an image stands in them, so they are the same on every PC. A commit elsewhere on main doesn't change them.

```powershell both
git rev-parse "${BASE}^{commit}"; git diff --stat "$BASE" -- :/compiler/m2/editions/E1 :/compiler/m2/editions/E2 :/compiler/m2/editions/E3      # 40 characters, then nothing
Select-String -Path "$E4/*.md" -Pattern PROPOSED -CaseSensitive                                        # nothing
git rev-list --count "$BASE..HEAD"                                                                     # 8
Select-String -Path docs/design/*.md -Pattern 'RECORD NAME' -CaseSensitive                              # nothing
```

## 2. The evaluator's images

`run.py` still names the two images of the old evaluator. These two digests, and that of `run.py` in `stream_reference.py`, can only be made on the PC.

```powershell pc
Py reference/ocaml/run.py build --toolchain $TOOLS --out "$W/regular"; $LASTEXITCODE           # last line 1, before it "built evaluator differs from the regular reference". Expected this once
Py reference/ocaml/run.py build --toolchain $TOOLS --out "$W/probe" --probe; $LASTEXITCODE     # last line 1, the same for the probe
Test-Path "$W/regular/evaluator.exe", "$W/regular/build.json", "$W/probe/evaluator.exe", "$W/probe/build.json"      # four times True. If not, the 1 had another cause: stop
Py "$P/tools/pin.py" "$W/regular" "$W/probe"                                                   # regular, probe, run.py, written
Py reference/ocaml/run.py build --toolchain $TOOLS --out "$W/regular2"; $LASTEXITCODE          # last line 0
Py reference/ocaml/run.py build --toolchain $TOOLS --out "$W/probe2" --probe; $LASTEXITCODE    # last line 0
Py compiler/check_pins.py; $LASTEXITCODE                                                       # last line 0
```

## 3. The tests of the images, and the last commit

```powershell pc
$U = "$W" -replace '\\', '/'; $BAD = 0; $E3 = 'compiler/m2/editions/E3/tests/run.py'
foreach ($K in 'regular2', 'probe2') { $C = "$U/$K/evaluator.exe {key} {observer} program-stdin {bytes}"; Py "$E4/tests/run.py" --set large --cmd $C; $BAD += $LASTEXITCODE; Py "$E4/tests/run.py" --set large --renamed --cmd $C; $BAD += $LASTEXITCODE }      # four times: 843 documents, 1686 runs: 1686 match ... Every run is a match
$H = (Get-FileHash "$W/regular2/evaluator.exe" -Algorithm SHA256).Hash.ToLower(); $J = (Get-FileHash "$W/probe2/evaluator.exe" -Algorithm SHA256).Hash.ToLower()
Py -I $E3 evaluator "$W/regular2/evaluator.exe" $H; $BAD += $LASTEXITCODE                      # last line PASS. "OTHER WORDS: 4 refusals of 2 documents" and a table before it are right, here and in the next three
Py -I $E3 evaluator "$W/regular2/evaluator.exe" $H renamed; $BAD += $LASTEXITCODE              # PASS, renamed
Py -I $E3 evaluator "$W/probe2/evaluator.exe" $J --probe; $BAD += $LASTEXITCODE                # PASS, probe
Py -I $E3 evaluator "$W/probe2/evaluator.exe" $J --probe renamed; $BAD += $LASTEXITCODE        # PASS, probe, renamed
Py "$D/a4_ends.py" --reference "$W/regular2/evaluator.exe"; $BAD += $LASTEXITCODE              # "failed": []
Py "$D/a4_storage.py" --reference "$W/regular2/evaluator.exe"; $BAD += $LASTEXITCODE            # "failed": []
Py "$D/e3_gaps.py" --evaluator "$W/regular2/evaluator.exe"; $BAD += $LASTEXITCODE              # "cases": 470, "evaluator": true, "failed": []
Py "$D/a4_texts.py" --cmd "$U/regular2/evaluator.exe {key} {observer} program-stdin {bytes}"; $BAD += $LASTEXITCODE      # 128 of 128 runs as they must be
Py "$D/a4_limit.py" "$W/regular2" "$N/limit"; $BAD += $LASTEXITCODE                            # {"cases": 23, "failed": [], "twins": 3, "unseen": []}
$SUITES = (Py -c "import sys; sys.path.insert(0,'reference/ocaml'); import run; print(*run.SUITES)") -split ' '; $SUITES.Count      # 13
foreach ($S in $SUITES) { foreach ($K in 'regular2', 'probe2') { Py reference/ocaml/run.py run --build "$W/$K" --out "$W/$K-$S" --suite $S; if ($LASTEXITCODE) { "STOP $K $S"; $BAD += 1 } } }      # 26 runs, no STOP
cmd /c "py -3 -B reference/ocaml/tools/source-gate/source_gate.py --sources $W/probe2 --base $W/main-probe --ocaml-root $TOOLS > $W/gate.json"; $BAD += $LASTEXITCODE      # 0
Py -c "import json,sys; r=json.load(open(sys.argv[1])); print([r.get(k) for k in ('exit','in_scope_count','open_item_count','error')])" "$W/gate.json"      # [0, 0, NUMBER, None]. NUMBER is the one for the owner
$BAD                                                                                           # 0. Anything else: no commit
```

```powershell pc
git add reference/ocaml/run.py compiler/m2/development/stream_reference.py
git commit -q -m 'Name the two images of the evaluator of edition 4'; $LASTEXITCODE            # 0
git status --porcelain                                                                         # nothing
git diff --stat HEAD~1                                                                         # two files: stream_reference.py and run.py
```

The source gate carries more rows as an open item than before. Expect **2,863 against the faster evaluator, and 0 in scope**: so counted twice on Linux by the tool of this repository with OCaml 5.5.2. The 2,803 and the 561 of earlier pages were counted in other ways. **Write the new number down. The owner says yes or no to it.**

## 4. What the PC still has to run, before the push

**First these five.** `a1_hand` matters most: its start `wide` shows what the pinned compiler does with a handed-over call of 12 arguments. Nobody has seen them end with the pinned compiler and these patches. The check of drivers and calls is stricter than on `edition-four-last`: it wants GCC's usual test after each helper that can say no. The fifth can't run on Linux at all. **If `a1_hand` or `a1_jumps` says that a right text is refused,** the pinned compiler writes it in another way than GCC 13 does, and the check in `check_image.py` (patch 5, [DRIVERS.md](../2026-12-24-edition-four-final/DRIVERS.md)) is too strict for it, not the program wrong: stop, and send that text.

```powershell pc
foreach ($T in 'a1_hand', 'a1_offer', 'a1_rules', 'a1_jumps') { Py "$D/$T.py" "$N/$T" *> "$N/$T.txt"; "$T exit $LASTEXITCODE" }      # four times exit 0
Py "$D/test_a1_import.py"; $LASTEXITCODE                                                        # last line 0
```

```powershell pc
foreach ($T in 'a4_set', 'a4_compared', 'a4_ends', 'a4_storage', 'e3_gaps', 'a1_deep', 'a1_frames', 'profile_names', 'a1_case', 'a1_order', 'a1_form', 'a1_kinds', 'a1_log', 'a1_analysis', 'a1_compared', 'e3_offer', 'e3_shared', 'e3_stops', 'runtime_finds') { Py "$D/$T.py" "$N/$T" *> "$N/$T.txt"; "$T exit $LASTEXITCODE" }      # nineteen times exit 0
Get-Content "$N/a4_set.txt" -Tail 1                                                             # "match": 2492, "incomplete": 12, "refused": 730, "no image": 12, "only reported": 126, "failed": []
Py "$P/tools/older.py" $M . "$N/older"; $LASTEXITCODE                                           # "as expected 12 profiles, both modes", then 0
Py "$D/gate_trial.py" stand-in "$N/trial"; $LASTEXITCODE                                        # last line 0
```

**The rows of the two long starts**, from the evaluator alone:

```powershell pc
Py "$D/long_rows.py" "$P/long/divides.json" "$N/divides" "$W/regular2"                          # 4 rows of divides: 140920402 and 141128520 bytes , 52013 records, end [10, 54013, 16010], ...
Py "$D/long_rows.py" "$P/long/never-divides.json" "$N/never" "$W/regular2"                      # 4 rows of never-divides: 148112924 and 148329038 bytes, 54012 records, end [11, 48010, 18011], ...
$DIG = 'f304b2ce1c0cff7a', 'df0fe549eafc3324', 'f2b3de681de3a5cf', 'aa653389db2da2d6'
Select-String -Path "$N/divides/CONTROLS.json", "$N/never/CONTROLS.json" -Pattern $DIG -SimpleMatch | Measure-Object | ForEach-Object Count      # 8
```

**Six rows have no whole command.** They need a *plan*, a file that binds a build, and nothing in the public repository makes one. Whoever has the maker of plans writes the command and its last line into the note. A row without them counts as open and stops the push.

| What | How it starts | Expected |
|---|---|---|
| one recursive start of edition 3 and one a4-pair start with a division, both build modes, in two steps | `Py compiler/m2/machine/a1_bundle.py START OUT MODE`, compile, measure, then again with `--frame FUNCTION=BYTES` for each function and `--fill-frame BYTES`; `Py compiler/m2/machine/check_image.py PLAN PLAN_SHA256 WORK RECEIPT` | exit 0, MATCH; `stack.D` in the manifest above 64 and equal in both modes |
| that recursive image one call below, at and above its `D`, 20 times each, both observers | the launcher | exit 0 each time, a stop only above. **One page fault stops the push** |
| the run above `D` | `stream_compare.py` with `--bytes` large enough | exit 2, incomplete, cause "stack guard" |
| one a4-pair division, and one stop after its commit | `stream_compare.py` | exit 0, agreement; exit 2, incomplete |
| the gate on a real plan | `Py compiler/m2/development/gate_trial.py plan NEW_DIR PLAN COMPARISON START` | exit 0 |
| the anchors of the planted controls | `Py compiler/m2/development/twins_anchors.py MAPPING.json build-evidence.zip` | exit 0 |

The two long starts as compiled programs come **after** the freeze: the gate lets a long row of edition 4 through only if it stands in `compiler/m2/frozen/A1/addenda/E4-A4-LONG/CONTROLS.json`.

**Of the calls in last place**, each with a plan, NOT RUN: the two-step build and `check_image.py`, both modes, for the starts `pass-on`, `waits`, `by-rules`, `entry-in-it`, `at-the-limit`, `widens` and `wide` of `a1_hand.json` (MATCH; the drivers `group_N` get a `--frame` too, each frame below 4,000); `hands` in the manifest of `pass-on` is `[["definition_1",17,"f.n8","g"],["definition_2",23,"g.n0","f"]]`; 300,000 turns with as much memory as 3,000. The whole list: part 4 of INSTALL.md on `claude/cloud-2026-12-23-last-place-final`.

**What must be made anew on the PC, all together:** the two images of the evaluator and their digests in `run.py`; the digest of `run.py` in `stream_reference.py`; every compiled image and receipt that binds a runtime source, `calls.py`, `arms.py`, `a1_bundle.py`, `check_image.py` or a file of the gate or the comparers; the rows with a plan; the two long rows; the number of the source gate.

## 5. The Lean text

Needs `elan` and 2.5 GB of free memory. It shares no file with the rest, so it can run beside sections 2 to 4, but not beside a native build. It reads the page, so it runs after section 1.

```powershell pc
Set-Location "$REPO/reference/lean/E4"
foreach ($C in 'quotes', 'pins', 'build', 'compare', 'later', 'edition3', 'testset') { Py "checks/$C.py" *> "$N/lean-$C.txt"; "$C exit $LASTEXITCODE" }      # seven times exit 0. `build` takes some minutes
lake env lean checks/Statements.lean; $LASTEXITCODE                                             # statements: 740, the pinned ones. 0
lake build '@loomE3/LoomE3'; $LASTEXITCODE; lake env lean checks/Beside.lean; $LASTEXITCODE      # twice 0. The second prints lists of names, and thirty of LoomE3.Pell as new: that is right
Set-Location $REPO
```

If `pins` names a file, the page isn't the one that the Lean text was read against: stop. That mustn't happen, since patch 7 brings the digests with it.

## 6. The run sheet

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

## Order and time

The times are those of this run on Linux, four processors, two to four tests side by side. **Nobody has measured any of it on Windows.** Write the wall time into the note.

| | What | Linux | At the same time as |
|---|---|---:|---|
| 0 | sections A to E | A to D 2 min, E 8 min | nothing, but for Lean of E beside the tests of D |
| 1 | section 0: pins, the old probe build, the import test | NOT RUN | nothing: a failure here ends the day |
| 2 | section 1: eight steps | 5 min | nothing: it changes the tree that builds and tests read |
| 3 | section 2: four builds, one after the other | NOT RUN with the pinned compiler | nothing: the tree isn't at rest |
| 4 | section 3: runs of the evaluator (set, edition 3, 26 suites, source gate) | 1 min | all of them side by side, and beside rows 5 to 7: they compile nothing. Only `a4_limit` does |
| 5 | section 4: the first five | 3 min | the runs of row 4 |
| 6 | the nineteen, one after the other: each compiles, and only one build runs at a time | 8 min | the runs of row 4, and the two long rows |
| 7 | the two long rows | 1.5 min | row 6 |
| 8 | section 5: the Lean text | 5 min | row 4. Not beside a native build |
| 9 | the rows with a plan, twenty launches each | NOT RUN | nothing: they measure the stack |

**Only a Windows PC can show:** the pinned compiler's images; the launcher, the mapped image and the gate on a real plan; the frames and the depth of the real stack; `check_pins.py`; the source gate; the probe build; `test_a1_import.py`; and whether this page runs on PowerShell 5.1.

## Back

- **Before the push everything can go:** close the window and delete `$ROOT`. The rows below save what is done already.
- **`STOP` or a wrong line in A to E, 2, 3 or 6:** do once what the table under "The window" says for this section. If it stops again, stop.
- **A `Step` that stopped before its commit:** if it said "doesn't apply", nothing has changed. Else `git apply --index -R "$P/$FORM/NAME.patch"`. Then `git status --porcelain` prints nothing.
- **Committed steps:** first take back what isn't committed. Then `git revert --no-edit "$BASE..HEAD"` takes back all of it, the last one first, and `git diff --stat $BASE` prints nothing. Never an earlier step alone. If a revert stops, `git revert --abort` and begin this line again.
- **A second try of a line that makes a folder:** first give the old folder, and its `.txt`, another name, such as `Rename-Item "$N/a1_hand" a1_hand.old1`. No tool here writes into a folder that exists, and in section 2 that refusal looks like the 1 that is expected.
- `$WORK` can stay. Nothing in the repository points to it. After "Back" take a new one.
