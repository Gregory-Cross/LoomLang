# Installing edition 4

PROPOSED. Nothing here is installed. This page takes the place of the INSTALL.md of `edition-four-reader`, and what its parts said about installing the two prices, the calls in last place and the Lean text. For **Windows PowerShell 5.1**, one page, no Git Bash.

**Seven patches, up to three more that the owner decides on, then the commit with the names of the owner's records, then the one with the two images, which only the PC can make.** They fit main at `875e89adacfd5bb1d9f25c46ac66f5e5d81348d2`, and any later main that doesn't change `compiler`, `reference`, `examples`, `docs/design` or `.gitattributes`. If the **faster evaluator** (`lean-and-evaluator`, part b) went in before, see section 6 first.

**Before you begin**, the owner has said (OWNER.md): which of the four points are on the page, whether `L` goes, whether zero shifted left gets its own row. Each answer chooses patches in section 1.

- Run every block in the root of the repository, in **one** PowerShell window, in this order. Paste one line, or one function, at a time.
- Behind `#` stands what must be seen. **If anything else is seen, stop** and go to "Back".
- Blocks marked `both` were run from this page on Linux, with PowerShell 7.4 set to hand over arguments as 5.1 does. Blocks marked `pc` are **NOT RUN** by anybody. **No block has run on PowerShell 5.1.**
- Hold the build slot, the run slot and the memory cap as AGENTS.md says. Their tools aren't in the public repository, so their commands can't stand here.
- `Step` commits by itself. If the team's commit tool must do it, take the line `git commit` out of `Step` and call the tool there. Decide that before you start.
- Never send the output of Git through `>` or a pipe into a file: PowerShell 5.1 would change the bytes.
- **Push all commits together.** Between the first and the last the tree isn't consistent: two images have no pin yet.
- **`RECORD NAME`** stands in patch 6 where the name of the owner's record belongs, which isn't public. Section 1 ends with putting the names in.

## 0. Fetch and check

```powershell both
$BRANCH = 'claude/cloud-2026-12-23-edition-four-whole'
$DIR = 'cloud-deliveries/2026-12-23-edition-four-whole'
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
Sums "$P/patches"; Sums "$P/last"; Sums "$P/order"                      # 7 OK, 7 OK, 3 OK
git diff --stat 875e89adacfd5bb1d9f25c46ac66f5e5d81348d2 HEAD -- compiler reference examples docs/design .gitattributes      # nothing
```

If you open a new window later: run this block again without the lines `New-Item`, `git fetch`, `git archive`, `Expand-Archive` and the last one; set `$BASE` and `$A` to the names that you wrote down (after a later `git fetch`, `FETCH_HEAD` is another commit); then the first two lines of the next block without `New-Item`, and the first two blocks of section 1, without the calls of `Step`. For DAY set `$COMMIT` too.

**If the last line prints something, main has moved under the patches.** Stop. If it is only the faster evaluator, go to section 6. Else the series has to be fitted: whoever does it runs the tests of each step on the fitted series, not only at the end. In the fit before this one a patch applied without a conflict, and its own test failed.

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
  git apply --index "$P/patches/$Name.patch"; if ($LASTEXITCODE) { "STOP: $Name doesn't apply"; return }
  git diff --cached --check; if ($LASTEXITCODE) { "STOP: white space in $Name"; return }
  foreach ($Test in $Tests) { $Words = $Test -split ' '; Py @Words *> "$WORK/last.txt"; if ($LASTEXITCODE) { Get-Content "$WORK/last.txt" -Tail 5; "STOP before the commit of ${Name}: $Test"; return } }
  git commit -q -m $Message; if ($LASTEXITCODE -or (git status --porcelain)) { "STOP: the commit of $Name"; return }
  "committed $Name $(git rev-parse --short=7 HEAD:compiler) $(git rev-parse --short=7 HEAD:reference/ocaml)"
}
$D = 'compiler/m2/development'; $I = 'compiler/m2/integration'; $E4 = 'compiler/m2/editions/E4'
$SHAPES = 'choice_shapes', 'arm_shapes', 'call_shapes', 'rule_shapes', 'export_shapes', 'form_values' | ForEach-Object { "$D/$_.py" }
$OLDGATE = 'p2_gate', 'p2_receive', 'p2_receive_e3', 'p2_runs', 'p2_verify' | ForEach-Object { "$I/${_}_test.py" }
$GATE = @("$I/p2_e4_test.py") + $OLDGATE
$COMPARE = "$D/stream_compare_test.py", "$D/long_rows_test.py"
$SET = "$E4/tests/run.py --check", "$E4/tests/run_test.py"
$PLAN = "$D/plan_runs.py trees", "$D/plan_runs.py kept"
$TABLES = "$D/a4_descriptor.py", "$D/a4_page.py"
```

```powershell both
Step '1-evaluator' 'Teach the reference evaluator the seven operations of a4-pair, at the prices of edition 4' ($COMPARE + $PLAN)
Step '2-edition' 'Add edition 4: its page, members, division, descriptor and test set' ($SET + $PLAN + $SHAPES)
Step '3-compiler' 'Let compiled programs of a4-pair do the seven operations' ($PLAN + $TABLES + $SHAPES + $COMPARE + $OLDGATE)
Step '4-judges' 'Teach the comparers, the long rows and the gate to judge edition 4 as its page does' ($COMPARE + $GATE + "$D/broken_off_test.py")
Step '5-last-place' 'Let a compiled program of a4-pair hand over a call of another definition in last place' ($SET + $PLAN + $TABLES + $SHAPES + $COMPARE + $GATE + "$D/broken_off_test.py")
Step '6-design' 'Enter the decisions on edition 4 in the design and the register'
Step '7-lean' 'Add the Lean text of edition 4'
```

**Then what the owner decided.** The folder `last` has these patches in the form for each choice. `Step` looks in `patches`, so `LastStep` looks in `last`.

```powershell both
function LastStep($Name, $Message) { $Q = $P; $script:P = "$WORK/last"; New-Item -ItemType Directory -Force "$WORK/last/patches" | Out-Null; Copy-Item "$Q/last/$Name.patch" "$WORK/last/patches"; Step $Name $Message ($SET + $PLAN + $TABLES + $COMPARE + "$D/broken_off_test.py"); $script:P = $Q }
```

| The owner says | Lines, in this order |
|---|---|
| yes to all four points | `LastStep '1-points' 'Say the four points beyond the five rules on the page of edition 4'` |
| yes to some of them | the same line, then the block "Some of the four". Then [POINTS.md](POINTS.md): the judges must learn each no by a reviewed patch before the freeze |
| no to all four | no line here, but [POINTS.md](POINTS.md): the judges must learn it by a reviewed patch before the freeze |
| `L` goes | `LastStep '2-without-L' 'Leave out a member that every reader can compute'`. Without `1-points`: `'2-without-L.no-1'` |
| zero shifted left gets its own row | `LastStep '3-shift-zero' 'Give zero shifted left a row of its own'`. Without an earlier one: `'3-shift-zero.no-1'`, `'3-shift-zero.no-2'`, `'3-shift-zero.no-1-2'` |

**Some of the four.** Write the numbers of the points that hold, here 1 and 3 as an example. Use it as the last step of this section, since the other two patches need the page with all four or with none.

```powershell pc
Py "$P/tools/points.py" . 1 3; git add -A; Py "$E4/tests/run_test.py"; $LASTEXITCODE              # points on the page: ['1', '3'], then the last lines "46 tests, all pass" and 0
git commit -q -m 'Leave out the points that the owner refused'; $LASTEXITCODE                      # 0
```

Each `Step` must print `committed`, its patch and the two names of this table, and no line `STOP`. The window doesn't stop by itself after a `STOP`.

| After patch | `compiler` | `reference/ocaml` |
|---|---|---|
| `1-evaluator` | `10fa456` | `713d14b` |
| `2-edition` | `787911a` | `713d14b` |
| `3-compiler` | `8b7c22e` | `713d14b` |
| `4-judges` | `4af6242` | `713d14b` |
| `5-last-place` | `15bf689` | `713d14b` |
| `6-design` | `15bf689` | `713d14b` |
| `7-lean` | `f7ab5e4` | `713d14b` |
| `1-points`, and no other of `last` | `8c72c60` | `713d14b` |
| `1-points`, `2-without-L`, and no other of `last` | `8fe9427` | `1186cfe` |
| `1-points`, `2-without-L`, `3-shift-zero`, and no other of `last` | `93aa5f4` | `07266c9` |
| `1-points`, `3-shift-zero.no-2`, and no other of `last` | `78c4893` | `4aa1a3e` |
| `2-without-L.no-1`, and no other of `last` | `c280837` | `1186cfe` |
| `2-without-L.no-1`, `3-shift-zero.no-1`, and no other of `last` | `3fc85f9` | `07266c9` |
| `3-shift-zero.no-1-2`, and no other of `last` | `f508c06` | `4aa1a3e` |

These are the names that Git gives to the two folders. A commit elsewhere on main doesn't change them.

```powershell both
git diff --stat $BASE -- compiler/m2/editions/E1 compiler/m2/editions/E2 compiler/m2/editions/E3      # nothing
Select-String -Path "$E4/*.md" -Pattern PROPOSED -CaseSensitive                                        # nothing
git rev-list --count "$BASE..HEAD"                                                                     # 7, one for each patch of `last`, and one for "Some of the four"
```

**The names of the owner's records.** In an editor that keeps UTF-8 and LF, put the name in place of each `RECORD NAME`: once in `docs/design/DESIGN.md`, nine times in `docs/design/DECISIONS.md`. **A row without a record goes out instead.**

```powershell pc
Select-String -Path docs/design/DESIGN.md, docs/design/DECISIONS.md -Pattern 'RECORD NAME' -CaseSensitive | ForEach-Object { "$($_.Filename) $($_.LineNumber)" }      # before: 10 lines. After the work: nothing
git diff --stat                                                                                        # the two files
git commit -q -a -m 'Name the records of the decisions on edition 4'; $LASTEXITCODE                    # 0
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
foreach ($K in 'regular2', 'probe2') { $C = "$U/$K/evaluator.exe {key} {observer} program-stdin {bytes}"; Py "$E4/tests/run.py" --set large --cmd $C; $BAD += $LASTEXITCODE; Py "$E4/tests/run.py" --set large --renamed --cmd $C; $BAD += $LASTEXITCODE }      # four times: 552 documents, 1104 runs: 1104 match ... Every run is a match (with 3-shift-zero 564 and 1128)
$H = (Get-FileHash "$W/regular2/evaluator.exe" -Algorithm SHA256).Hash.ToLower(); $J = (Get-FileHash "$W/probe2/evaluator.exe" -Algorithm SHA256).Hash.ToLower()
Py -I $E3 evaluator "$W/regular2/evaluator.exe" $H; $BAD += $LASTEXITCODE                      # PASS
Py -I $E3 evaluator "$W/regular2/evaluator.exe" $H renamed; $BAD += $LASTEXITCODE              # PASS, renamed
Py -I $E3 evaluator "$W/probe2/evaluator.exe" $J --probe; $BAD += $LASTEXITCODE                # PASS, probe
Py -I $E3 evaluator "$W/probe2/evaluator.exe" $J --probe renamed; $BAD += $LASTEXITCODE        # PASS, probe, renamed
Py "$D/a4_ends.py" --reference "$W/regular2/evaluator.exe"; $BAD += $LASTEXITCODE              # "failed": []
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

The source gate carries more rows as an open item than before. The last public count, 561 more, is of an older evaluator with other prices: NOT RUN for this one. **Write the new number down. The owner says yes or no to it.**

## 4. What the PC still has to run, before the push

**First these five.** `a1_hand` matters most: its start `wide` shows what the pinned compiler does with a handed-over call of 12 arguments. Nobody has seen them end with the pinned compiler and these patches. The fifth can't run on Linux at all.

```powershell pc
foreach ($T in 'a1_hand', 'a1_offer', 'a1_rules', 'a1_jumps') { Py "$D/$T.py" "$N/$T" *> "$N/$T.txt"; "$T exit $LASTEXITCODE" }      # four times exit 0
Py "$D/test_a1_import.py"; $LASTEXITCODE                                                        # last line 0
```

```powershell pc
foreach ($T in 'a4_set', 'a4_compared', 'a4_ends', 'a1_deep', 'a1_frames', 'profile_names', 'a1_case', 'a1_order', 'a1_form', 'a1_kinds', 'a1_log', 'a1_analysis', 'a1_compared', 'e3_offer', 'e3_shared', 'e3_stops', 'runtime_finds') { Py "$D/$T.py" "$N/$T" *> "$N/$T.txt"; "$T exit $LASTEXITCODE" }      # seventeen times exit 0
Get-Content "$N/a4_set.txt" -Tail 1                                                             # "match": 1856, "incomplete": 12, "refused": 252, "no image": 12, "only reported": 76, "failed": []
Py "$P/tools/older.py" $M . "$N/older"; $LASTEXITCODE                                           # "as expected 12 profiles, both modes", then 0
Py "$D/gate_trial.py" stand-in "$N/trial"; $LASTEXITCODE                                        # last line 0
```

**The rows of the two long starts**, from the evaluator alone:

```powershell pc
Py "$D/long_rows.py" "$P/long/divides.json" "$N/divides" "$W/regular2"                          # 4 rows of divides: 140934402 and 141142520 bytes, 52013 records, end [10, 54013, 16010], ...
Py "$D/long_rows.py" "$P/long/never-divides.json" "$N/never" "$W/regular2"                      # 4 rows of never-divides: 148112933 and 148329047 bytes, 54012 records, end [11, 48010, 18011], ...
$DIG = '6bfdbd829ee8f1aa', 'dc416ea181122ffc', 'c658bdaec748d17a', '3e552c8b723149de'             # or those of the table below
Select-String -Path "$N/divides/CONTROLS.json", "$N/never/CONTROLS.json" -Pattern $DIG -SimpleMatch | Measure-Object | ForEach-Object Count      # 8
```

The bytes and digests above are those without patches of `last` that change records. `1-points` changes none.

| If this is in | then | bytes | digests begin with |
|---|---|---|---|
| `2-without-L` | `divides` | 140920402 and 141128520 | `f304b2ce1c0cff7a`, `df0fe549eafc3324` |
| `3-shift-zero` | `never-divides` | 148112924 and 148329038 | `f2b3de681de3a5cf`, `aa653389db2da2d6` |

With `3-shift-zero` the set has 564 documents and 1,128 runs in place of 552 and 1,104 (178 in the small set), and `a4_set` says 1904 matches in place of 1856.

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
$env:PYTHONUTF8 = '1'; Set-Location reference\lean\E4
foreach ($C in 'quotes', 'pins', 'build', 'compare', 'later', 'edition3', 'testset') { Py "checks/$C.py" *> "$N/lean-$C.txt"; "$C exit $LASTEXITCODE" }      # seven times exit 0. `build` takes some minutes
lake env lean checks/Statements.lean; $LASTEXITCODE                                             # statements: 734 (740 with 3-shift-zero), the pinned ones. 0
lake build '@loomE3/LoomE3'; $LASTEXITCODE; lake env lean checks/Beside.lean; $LASTEXITCODE      # twice 0
Set-Location ..\..\..
```

If `pins` names a file, the page isn't the one that the Lean text was read against: stop. That mustn't happen, since each patch of `last` brings the digests with it.

**Then push all commits at once**, by row 9 of [DAY.md](DAY.md).

## Order and time

The times are those of this run on Linux, four processors, two to four tests side by side. **Nobody has measured any of it on Windows.** Write the wall time into the note.

| | What | Linux | At the same time as |
|---|---|---:|---|
| 1 | section 0: pins, the old probe build, the import test | NOT RUN | nothing: a failure here ends the day |
| 2 | section 1: seven steps and those of `last` | 5 min | nothing: it changes the tree that builds and tests read |
| 3 | section 2: four builds, one after the other | NOT RUN with the pinned compiler | nothing: the tree isn't at rest |
| 4 | section 3: runs of the evaluator (set, edition 3, 26 suites, source gate) | 1 min | all of them side by side, and beside rows 5 to 7: they compile nothing. Only `a4_limit` does |
| 5 | section 4: the first five | 3 min | the runs of row 4 |
| 6 | the seventeen, one after the other: each compiles, and only one build runs at a time | 8 min | the runs of row 4, and the two long rows |
| 7 | the two long rows | 1.5 min | row 6 |
| 8 | section 5: the Lean text | 5 min | row 4. Not beside a native build |
| 9 | the rows with a plan, twenty launches each | NOT RUN | nothing: they measure the stack |

**Only a Windows PC can show:** the pinned compiler's images; the launcher, the mapped image and the gate on a real plan; the frames and the depth of the real stack; `check_pins.py`; the source gate; the probe build; `test_a1_import.py`; and whether this page runs on PowerShell 5.1.

## Back

- **A `Step` that stopped before its commit:** if it said "doesn't apply", nothing has changed. Else `git apply --index -R "$P/patches/NAME.patch"`, for a `LastStep` `"$P/last/NAME.patch"`. For "Some of the four": `git checkout HEAD -- compiler/m2/editions/E4 reference/lean/E4`. Then `git status --porcelain` prints nothing.
- **In section 3 before the commit:** `git checkout HEAD -- reference/ocaml/run.py compiler/m2/development/stream_reference.py`.
- **Committed steps:** first take back what isn't committed. Then `git revert --no-edit "$BASE..HEAD"` takes back all of it, the last one first, and `git diff --stat $BASE` prints nothing. Never an earlier step alone. If a revert stops, `git revert --abort` and begin this line again.
- `$WORK` can stay. Nothing in the repository points to it.

## 6. If the faster evaluator is on main already

`claude/cloud-2026-12-23-lean-and-evaluator`, part b, will probably go in first. Then the tables of places and the pins of the evaluator are others, and `patches/1-evaluator.patch` doesn't apply. **Only patches that touch `reference/ocaml` change; 2 to 7 and `1-points` keep their bytes.**

| Take | In place of |
|---|---|
| `order/1-evaluator.patch` | `patches/1-evaluator.patch` |
| `order/2-without-L.patch`, on `1-points` | `last/2-without-L.patch` |
| `order/3-shift-zero.patch`, on both | `last/3-shift-zero.patch` |

```powershell pc
Copy-Item "$P/order/1-evaluator.patch" "$P/patches/1-evaluator.patch" -Force; Copy-Item "$P/order/2-without-L.patch", "$P/order/3-shift-zero.patch" "$P/last" -Force
```

- They leave `RUNNER_SHA256` in `stream_reference.py` alone: `pin.py` writes it in section 2. **So between patch 1 and section 2 that digest is an old one.** `check_pins.py` isn't asked there.
- `$BASE` is then a main with the faster evaluator, and its probe image is the one that the source gate compares with (`main-probe` in section 0).
- The names under `reference/ocaml` in the table of section 1 are others then: after patch 1 `da33dc1`, after `2-without-L` `223f16c`, after `3-shift-zero` `6857f44`. Those of `compiler` differ too, by that one digest.
- For another choice of `last` (without the first or the second) these two must be made again on Linux: [tools/README.md](tools/README.md).
- Nothing else has to be read again: the changed lines of `program.ml` are the same.
