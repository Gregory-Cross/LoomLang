# Installing edition 4

PROPOSED. Nothing here is installed. **Only if the owner says yes to exit 3 at the limit on open calls.** Else the page of `last-lines-four` holds. The two differ in what [CHANGE-OVER.md](../2026-12-24-guard-exit/CHANGE-OVER.md) lists. For **Windows PowerShell 5.1**, one page, no Git Bash.

**This page is that of `guard-exit` with one patch more, `9-two-reasons`, from the branch of this folder.** Everything else is as there.

**Nine patches, then one commit with the two images, which only the PC can make.** They fit main at `c6ef29ca` with the eleven commits of `claude/cloud-2026-12-23-three-installs` (all but 04, which main has), so the faster evaluator is in already. There is one form only: the member `L` is gone. The patch [e3-words.patch](../2026-12-24-edition-four-final/e3-words.patch) isn't part of this page: patch 3 holds all of it. It is for main alone, if edition 4 waits. If it is on main already, take [3-after-e3-words.patch](../2026-12-24-guard-exit/3-after-e3-words.patch) in place of `3-compiler.patch`; the other seven stay, and the name of `machine` is `eeee351` until patch 3 is in.

- Run every block in the root of the repository, in **one** PowerShell window, in this order. Paste one line, or one function, at a time.
- Behind `#` stands what must be seen. **If anything else is seen, stop** and go to "Back".
- Blocks marked `both` were run from this page on Linux, with PowerShell 7.4 set to hand over arguments as 5.1 does. Blocks marked `pc` are **NOT RUN** by anybody. **No block has run on PowerShell 5.1.**
- Hold the build slot, the run slot and the memory cap as AGENTS.md says. Their tools aren't in the public repository, so their commands can't stand here.
- `Step` commits by itself. If the team's commit tool must do it, take the line `git commit` out of `Step` and call the tool there. Decide that before you start.
- Never send the output of Git through `>` or a pipe into a file: PowerShell 5.1 would change the bytes.
- **Push all commits together.** Between the first and the last the tree isn't consistent: two images have no pin yet.

## 0. Fetch and check

```powershell both
$BRANCH = 'claude/cloud-2026-12-24-guard-exit'
$DIR = 'cloud-deliveries/2026-12-24-guard-exit'
$FORM = 'series'
$env:PYTHONUTF8 = '1'                                                # for this window: some tests print letters that the Windows code page lacks, and would stop
$env:GIT_CONFIG_COUNT = '1'; $env:GIT_CONFIG_KEY_0 = 'core.autocrlf'; $env:GIT_CONFIG_VALUE_0 = 'false'      # for this window: else patch 1 writes CR LF and its step stops
if (-not $WORK) { $WORK = 'C:\LoomBuild\four' }                      # a new folder outside the repository, without spaces
if (-not $PYTHON) { $PYTHON = 'py.exe', '-3' }
function Py { $global:LASTEXITCODE = 99; $X = @($PYTHON | Select-Object -Skip 1) + '-B' + $args; & @($PYTHON)[0] @X }      # 99 stays if Python isn't found: else an old 0 would count as passed
Py --version                                                          # Python 3.12 or later: check_pins.py needs it
git status --porcelain                                                # nothing
$BASE = git rev-parse HEAD; $BASE                                     # 40 characters. Write them down: "Back" needs them
New-Item -ItemType Directory $WORK | Out-Null
git fetch -q origin $BRANCH; $LASTEXITCODE                              # 0
$A = git rev-parse FETCH_HEAD; $A                                     # 40 characters: write them down
git archive --format=zip -o "$WORK/d.zip" $A $DIR; $LASTEXITCODE                              # 0
Expand-Archive "$WORK/d.zip" "$WORK/d"
$P = "$WORK/d/$DIR"
function Sums($Folder) { Get-Content "$Folder/SHA256SUMS" | ForEach-Object { $H, $F = $_ -split '\s+', 2; if ((Get-FileHash "$Folder/$F" -Algorithm SHA256).Hash -ne $H) { "WRONG $F" } else { 'OK' } } | Group-Object | ForEach-Object { "$($_.Count) $($_.Name)" } }
Sums "$P/$FORM"                                                       # 8 OK
git fetch -q origin claude/cloud-2026-12-24-two-reasons; $LASTEXITCODE                 # 0. The ninth patch has a branch of its own
$A9 = git rev-parse FETCH_HEAD; $A9                                   # 40 characters: write them down
git archive --format=zip -o "$WORK/d9.zip" $A9 cloud-deliveries/2026-12-24-two-reasons/series; $LASTEXITCODE      # 0
Expand-Archive "$WORK/d9.zip" "$WORK/d9"
$P9 = "$WORK/d9/cloud-deliveries/2026-12-24-two-reasons/series"
Sums $P9                                                              # 1 OK
Copy-Item "$P9/9-two-reasons.patch" "$P/$FORM"
function Names { ('compiler/m2/editions', 'compiler/m2/machine', 'compiler/m2/runtime', 'compiler/m2/integration', 'reference/ocaml/src' | ForEach-Object { git rev-parse --short=7 "HEAD:$_" }) -join ' ' }
Names                                                                 # 8be06e3 1dc8510 beb58f4 bb9c1c3 ef6cf1c
```

If you open a new window later: run this block again without the lines `New-Item`, `git fetch`, `git archive`, `Expand-Archive` and the last one; set `$BASE`, `$A` and `$A9` to the names that you wrote down (after a later `git fetch`, `FETCH_HEAD` is another commit); then the first two lines of the next block without `New-Item`, and the first block of section 1. A `$WORK` of your own you set before all this. `git log --oneline "$BASE..HEAD"` shows which steps are in. Section 3 always begins again at its first line, with the old folders renamed: `$BAD` is lost with the window. For DAY set `$COMMIT` too.

**If the last line prints other names, main isn't the one that the patches fit.** Stop. If the packages of `three-installs` aren't in yet, they come first. Else the series has to be fitted: whoever does it runs the tests of each step on the fitted series, not only at the end. In the fit before this one a patch applied without a conflict, and its own test failed.

**Before the first patch.** A second clone keeps the old main, since the tree can't make these things any more once patch 1 is in.

```powershell pc
$TOOLS = $env:LOOM_OCAML_TOOLCHAIN; Test-Path $TOOLS                                          # True. The path must have no space
$W = "$WORK/w"; $N = "$WORK/n"; $M = "$WORK/m"; New-Item -ItemType Directory $W, $N | Out-Null
git clone -q . $M; git -C $M checkout -q $BASE; $LASTEXITCODE                                  # 0
Py compiler/check_pins.py; $LASTEXITCODE                                                       # last line 0. If not, it isn't the patches: stop
Py reference/ocaml/run.py build --toolchain $TOOLS --out "$W/main-probe" --probe; $LASTEXITCODE        # last line 0. The source gate compares with it
Py compiler/m2/development/test_a1_import.py; $LASTEXITCODE                                    # last line 0
```

## 1. The patches

```powershell both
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
```

```powershell both
Step '1-evaluator' 'Teach the reference evaluator the seven operations of a4-pair, at the prices of edition 4' ($COMPARE + $PLAN)
Step '2-edition' 'Add edition 4: its page, members, division, descriptor and test set' ($SET + $PLAN + $SHAPES)
Step '3-compiler' 'Let compiled programs of a4-pair do the seven operations' ($WHOLE + $TABLES + $SHAPES + $COMPARE + $OLDGATE)
Step '4-judges' 'Teach the comparers, the long rows and the gate to judge edition 4 as its page does' ($COMPARE + $GATE + "$D/broken_off_test.py")
Step '5-last-place' 'Let a compiled program of a4-pair hand over a call of another definition in last place' ($SET + $WHOLE + $TABLES + $SHAPES + $COMPARE + $GATE + "$D/broken_off_test.py")
Step '6-design' 'Enter the decisions on edition 4 in the design and the register'
Step '7-lean' 'Add the Lean text of edition 4'
Step '8-old-gaps' 'Add a kept test of edition 3 for what its frozen set cannot see'
Step '9-two-reasons' 'Add 52 starts in which two reasons to end meet to the set of edition 4, and one for edition 3' ($SET + $PLAN)
```

Each `Step` must print `committed`, its patch and the five names of its table, and no line `STOP`. The window doesn't stop by itself after a `STOP`: paste the next `Step` only when the one before it printed `committed`.

| After patch | `editions` | `machine` | `runtime` | `integration` | `src` |
|---|---|---|---|---|---|
| `1-evaluator` | `8be06e3` | `1dc8510` | `beb58f4` | `bb9c1c3` | `69f7669` |
| `2-edition` | `3dfd8ef` | `1dc8510` | `beb58f4` | `bb9c1c3` | `69f7669` |
| `3-compiler` | `3dfd8ef` | `0691adc` | `1558e94` | `2f95dd3` | `69f7669` |
| `4-judges` | `3dfd8ef` | `fce6078` | `1558e94` | `d90c98a` | `69f7669` |
| `5-last-place` | `7953676` | `a2db4bd` | `e91b943` | `d90c98a` | `69f7669` |
| `6-design` | `7953676` | `a2db4bd` | `e91b943` | `d90c98a` | `69f7669` |
| `7-lean` | `7953676` | `a2db4bd` | `e91b943` | `d90c98a` | `69f7669` |
| `8-old-gaps` | `7953676` | `a2db4bd` | `e91b943` | `d90c98a` | `69f7669` |
| `9-two-reasons` | `ee146c2` | `a2db4bd` | `e91b943` | `d90c98a` | `69f7669` |

These are the names that Git gives to the folders `editions`, `machine`, `runtime` and `integration` of `compiler/m2` and to `reference/ocaml/src`. No digest of an image stands in them, so they are the same on every PC. A commit elsewhere on main doesn't change them.

```powershell both
git rev-parse "${BASE}^{commit}"; git diff --stat "$BASE" -- :/compiler/m2/editions/E1 :/compiler/m2/editions/E2 :/compiler/m2/editions/E3      # 40 characters, then nothing
Select-String -Path "$E4/*.md" -Pattern PROPOSED -CaseSensitive                                        # nothing
git rev-list --count "$BASE..HEAD"                                                                     # 9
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
foreach ($K in 'regular2', 'probe2') { $C = "$U/$K/evaluator.exe {key} {observer} program-stdin {bytes}"; Py "$E4/tests/run.py" --set large --cmd $C; $BAD += $LASTEXITCODE; Py "$E4/tests/run.py" --set large --renamed --cmd $C; $BAD += $LASTEXITCODE }      # four times: 895 documents, 1790 runs: 1790 match ... Every run is a match
$H = (Get-FileHash "$W/regular2/evaluator.exe" -Algorithm SHA256).Hash.ToLower(); $J = (Get-FileHash "$W/probe2/evaluator.exe" -Algorithm SHA256).Hash.ToLower()
Py -I $E3 evaluator "$W/regular2/evaluator.exe" $H; $BAD += $LASTEXITCODE                      # last line PASS. "OTHER WORDS: 4 refusals of 2 documents" and a table before it are right, here and in the next three
Py -I $E3 evaluator "$W/regular2/evaluator.exe" $H renamed; $BAD += $LASTEXITCODE              # PASS, renamed
Py -I $E3 evaluator "$W/probe2/evaluator.exe" $J --probe; $BAD += $LASTEXITCODE                # PASS, probe
Py -I $E3 evaluator "$W/probe2/evaluator.exe" $J --probe renamed; $BAD += $LASTEXITCODE        # PASS, probe, renamed
Py "$D/a4_ends.py" --reference "$W/regular2/evaluator.exe"; $BAD += $LASTEXITCODE              # "failed": []
Py "$D/a4_storage.py" --reference "$W/regular2/evaluator.exe"; $BAD += $LASTEXITCODE            # "failed": []
Py "$D/e3_gaps.py" --evaluator "$W/regular2/evaluator.exe"; $BAD += $LASTEXITCODE              # "cases": 474, "evaluator": true, "failed": []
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

The source gate carries more rows as an open item than before. Expect **near 2,800 against the faster evaluator, and 0 in scope**: 2,803 with a copy of the tool for OCaml 5.3 on Linux, counted before two small repairs in the evaluator's words (`review-judges-four`), so the last digits can differ. The 561 of an earlier page counts something else. **Write the new number down. The owner says yes or no to it.**

## 4. What the PC still has to run, before the push

**First these five.** `a1_hand` matters most: its start `wide` shows what the pinned compiler does with a handed-over call of 12 arguments. Nobody has seen them end with the pinned compiler and these patches. The check of drivers and calls is stricter than on `edition-four-last`: it wants GCC's usual test after each helper that can say no. The fifth can't run on Linux at all. **If `a1_hand` or `a1_jumps` says that a right text is refused,** the pinned compiler writes it in another way than GCC 13 does, and the check in `check_image.py` (patch 5, [DRIVERS.md](../2026-12-24-edition-four-final/DRIVERS.md)) is too strict for it, not the program wrong: stop, and send that text.

```powershell pc
foreach ($T in 'a1_hand', 'a1_offer', 'a1_rules', 'a1_jumps') { Py "$D/$T.py" "$N/$T" *> "$N/$T.txt"; "$T exit $LASTEXITCODE" }      # four times exit 0
Py "$D/test_a1_import.py"; $LASTEXITCODE                                                        # last line 0
```

```powershell pc
foreach ($T in 'a4_set', 'a4_compared', 'a4_ends', 'a4_storage', 'e3_gaps', 'a1_deep', 'a1_frames', 'profile_names', 'a1_case', 'a1_order', 'a1_form', 'a1_kinds', 'a1_log', 'a1_analysis', 'a1_compared', 'e3_offer', 'e3_shared', 'e3_stops', 'runtime_finds') { Py "$D/$T.py" "$N/$T" *> "$N/$T.txt"; "$T exit $LASTEXITCODE" }      # nineteen times exit 0
Get-Content "$N/a4_set.txt" -Tail 1                                                             # "match": 2688, "incomplete": 12, "refused": 730, "no image": 24, "only reported": 126, "failed": []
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
| that recursive image one call below, at and above its `D`, 20 times each, both observers | the launcher | a stop only above. Exit 0 each time for the start of edition 3. An a4-pair image has exit 3 above, with `m1 child: stack guard`. **One page fault stops the push** |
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
$env:PYTHONUTF8 = '1'; Set-Location reference\lean\E4
foreach ($C in 'quotes', 'pins', 'build', 'compare', 'later', 'edition3', 'testset') { Py "checks/$C.py" *> "$N/lean-$C.txt"; "$C exit $LASTEXITCODE" }      # seven times exit 0. `build` takes some minutes
lake env lean checks/Statements.lean; $LASTEXITCODE                                             # statements: 740, the pinned ones. 0
lake build '@loomE3/LoomE3'; $LASTEXITCODE; lake env lean checks/Beside.lean; $LASTEXITCODE      # twice 0
Set-Location ..\..\..
```

If `pins` names a file, the page isn't the one that the Lean text was read against: stop. That mustn't happen, since patch 7 brings the digests with it.

**Then push all commits at once**, by row 9 of [DAY.md](DAY-guard-exit.md).

## Order and time

The times are those of this run on Linux, four processors, two to four tests side by side. **Nobody has measured any of it on Windows.** Write the wall time into the note.

| | What | Linux | At the same time as |
|---|---|---:|---|
| 1 | section 0: pins, the old probe build, the import test | NOT RUN | nothing: a failure here ends the day |
| 2 | section 1: nine steps | 5 min | nothing: it changes the tree that builds and tests read |
| 3 | section 2: four builds, one after the other | NOT RUN with the pinned compiler | nothing: the tree isn't at rest |
| 4 | section 3: runs of the evaluator (set, edition 3, 26 suites, source gate) | 1 min | all of them side by side, and beside rows 5 to 7: they compile nothing. Only `a4_limit` does |
| 5 | section 4: the first five | 3 min | the runs of row 4 |
| 6 | the nineteen, one after the other: each compiles, and only one build runs at a time | 8 min | the runs of row 4, and the two long rows |
| 7 | the two long rows | 1.5 min | row 6 |
| 8 | section 5: the Lean text | 5 min | row 4. Not beside a native build |
| 9 | the rows with a plan, twenty launches each | NOT RUN | nothing: they measure the stack |

**Only a Windows PC can show:** the pinned compiler's images; the launcher, the mapped image and the gate on a real plan; the frames and the depth of the real stack; `check_pins.py`; the source gate; the probe build; `test_a1_import.py`; and whether this page runs on PowerShell 5.1.

## Back

- **A `Step` that stopped before its commit:** if it said "doesn't apply", nothing has changed. Else `git apply --index -R "$P/$FORM/NAME.patch"`. Then `git status --porcelain` prints nothing.
- **In section 3 before the commit:** `git checkout HEAD -- reference/ocaml/run.py compiler/m2/development/stream_reference.py`.
- **Committed steps:** first take back what isn't committed. Then `git revert --no-edit "$BASE..HEAD"` takes back all of it, the last one first, and `git diff --stat $BASE` prints nothing. Never an earlier step alone. If a revert stops, `git revert --abort` and begin this line again.
- **A second try of a line that makes a folder:** first give the old folder, and its `.txt`, another name, such as `Rename-Item "$N/a1_hand" a1_hand.old1`. No tool here writes into a folder that exists, and in section 2 that refusal looks like the 1 that is expected.
- `$WORK` can stay. Nothing in the repository points to it. After "Back" take a new one.
