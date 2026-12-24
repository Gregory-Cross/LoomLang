# Installing edition 4

PROPOSED. Nothing here is installed. This page takes the place of the INSTALL.md of `edition-four-final`. It is for **Windows PowerShell 5.1**, and one page is enough: no Git Bash.

**Seventeen patches, seventeen commits, then one commit that only the PC can make.** They fit main at `841eb91f13d22a39ee7c0df37af62a899f774bc8`, and any later main that doesn't change `compiler`, `reference/ocaml` or `.gitattributes`. Main at `875e89ad`, the last one seen, is such a one.

- Run every block in the root of the repository, in **one** PowerShell window, in this order. Paste one line, or one function, at a time.
- Behind `#` stands what must be seen. **If anything else is seen, stop** and go to "Back".
- Blocks marked `both` were run from this page on Linux, with PowerShell 7.4 set to hand over arguments as 5.1 does. Blocks marked `pc` are **NOT RUN** by anybody. **No block has run on PowerShell 5.1.**
- Hold the build slot, the run slot and the memory cap as AGENTS.md says. Their tools aren't in the public repository, so their commands can't stand here.
- `Step` commits by itself. If the team's commit tool must do it, take the line `git commit` out of `Step` and call the tool there. Decide that before you start.
- Never send the output of Git through `>` or a pipe into a file: PowerShell 5.1 would change the bytes.
- **Push all eighteen commits together.** Between the first and the last the tree isn't consistent.

## 0. Fetch and check

```powershell both
$A = 'e51a360b89aa23afff7b10a1782f7694ead861a2'
$DIR = 'cloud-deliveries/2026-12-23-edition-four-reader'
if (-not $WORK) { $WORK = 'C:\LoomBuild\four' }                      # a new folder outside the repository, without spaces
if (-not $PYTHON) { $PYTHON = 'py.exe', '-3' }
function Py { $global:LASTEXITCODE = 99; $X = @($PYTHON | Select-Object -Skip 1) + '-B' + $args; & @($PYTHON)[0] @X }      # 99 stays if Python isn't found: else an old 0 would count as passed
Py --version                                                          # Python 3.10 or later
git status --porcelain                                                # nothing
$BASE = git rev-parse HEAD; $BASE                                     # 40 characters. Write them down: "Back" needs them
New-Item -ItemType Directory $WORK | Out-Null
git fetch -q origin claude/cloud-2026-12-23-edition-four-reader; $LASTEXITCODE               # 0
git archive --format=zip -o "$WORK/d.zip" $A $DIR; $LASTEXITCODE                              # 0
Expand-Archive "$WORK/d.zip" "$WORK/d"
$P = "$WORK/d/$DIR"
function Sums($Folder) { Get-Content "$Folder/SHA256SUMS" | ForEach-Object { $H, $F = $_ -split '\s+', 2; if ((Get-FileHash "$Folder/$F" -Algorithm SHA256).Hash -ne $H) { "WRONG $F" } else { 'OK' } } | Group-Object | ForEach-Object { "$($_.Count) $($_.Name)" } }
Sums "$P/patches"                                                     # 17 OK
git diff --stat 841eb91f13d22a39ee7c0df37af62a899f774bc8 HEAD -- compiler reference/ocaml .gitattributes      # nothing
```

If you open a new window later, run this block again without the lines `New-Item`, `git fetch`, `git archive` and `Expand-Archive`, and set `$BASE` to the name that you wrote down.

**If the last line prints something, main has moved under the patches.** Then the series is fitted first, which needs the Bash of Git for Windows: `& 'C:\Program Files\Git\bin\bash.exe' "$P/tools/refit.sh" . 841eb91f13d22a39ee7c0df37af62a899f774bc8 "$P/patches" HEAD "$WORK/fitted"`. Last line: `17 patches: nothing changed but line numbers and context`. It prints a new table of trees, and `LOOK` lines, which a person reads. **Also run the tests of each step on the fitted series**: here a patch applied without a conflict, and its own test failed (patch 5, see REPORT.md). Then `$P = "$WORK/fitted"` for section 1 alone.

**Before the first patch.** A second clone keeps the old main, since the tree can't make these things any more once patch 1 is in.

```powershell pc
$TOOLS = $env:LOOM_OCAML_TOOLCHAIN; Test-Path $TOOLS                                          # True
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
$GATE = 'p2_e4', 'p2_gate', 'p2_receive', 'p2_receive_e3', 'p2_runs', 'p2_verify' | ForEach-Object { "$I/${_}_test.py" }
$COMPARE = "$D/stream_compare_test.py", "$D/long_rows_test.py"
$SET = "$E4/tests/run.py --check", "$E4/tests/run_test.py"
```

```powershell both
Step '1-evaluator' 'Teach the reference evaluator seven operations of profile a4-pair'
Step '2-compiler' 'Let compiled programs of a4-pair do the seven operations' "$D/choice_shapes.py"
Step '3-tests' 'Keep tests of the seven operations' "$D/plan_runs.py trees"
Step '4-gate' 'Teach the comparer and the gate profile a4-pair' ($COMPARE + $GATE)
Step '5-depth' 'Compute the depth of a compiled program from its frames' $COMPARE
Step '6-one-exit' 'End every limit of an E4 build with exit 3' $COMPARE
Step '7-set-and-words' 'Hold the set to its digests, and say what meets the limit'
Step '8-page' 'Add the page of edition 4' "$D/choice_shapes.py"
Step '9-decisions-and-set' 'Put the five decisions into every part, and add the final test set' ($SET + "$D/plan_runs.py trees" + "$D/plan_runs.py kept" + "$D/a4_descriptor.py" + $COMPARE + $GATE)
Step '10-broken-off' 'Hold what a broken-off run wrote against the record' $SET
Step '11-limit-test' 'Test the evaluator''s limit on the length of a number'
Step '12-words' 'Say five things on the page of edition 4 more clearly'
Step '13-mays' 'Settle five small doubts on the page of edition 4'
Step '14-one-answer' 'Give a run that broke off one answer on the page and in the runner' ($SET + $COMPARE)
Step '15-long-rows' 'Let long rows hold edition 4, and count what a rule and a division acquire' ($COMPARE + $GATE)
Step '16-comparers' 'Judge a run that broke off in the comparers as the page of edition 4 does' ($COMPARE + "$D/broken_off_test.py")
Step '17-own-stop' 'Settle two runs that stop of their own accord, on the page and in the runner' ($SET + "$D/broken_off_test.py")
```

Each line must print `committed`, its patch and the two names of this table, and no line `STOP`. The window doesn't stop by itself after a `STOP`. Patch 9 also prints a warning of `git apply` about one line with white space: that is the document that tests white space.

| After patch | `compiler` | `reference/ocaml` |
|---|---|---|
| `1-evaluator` | `ac49e15` | `79c77cb` |
| `2-compiler` | `55d4149` | `79c77cb` |
| `3-tests` | `d6bcf8c` | `79c77cb` |
| `4-gate` | `7a6c2ae` | `79c77cb` |
| `5-depth` | `7bd6f0b` | `79c77cb` |
| `6-one-exit` | `665eac7` | `79c77cb` |
| `7-set-and-words` | `18c3536` | `b4c42d1` |
| `8-page` | `ef147e7` | `b4c42d1` |
| `9-decisions-and-set` | `a4030ff` | `c509a82` |
| `10-broken-off` | `bea78d1` | `c509a82` |
| `11-limit-test` | `086ef98` | `c509a82` |
| `12-words` | `2cf9a3c` | `c509a82` |
| `13-mays` | `597adf3` | `c509a82` |
| `14-one-answer` | `88b2b9c` | `c509a82` |
| `15-long-rows` | `1e89f7f` | `c509a82` |
| `16-comparers` | `f6f8ca2` | `c509a82` |
| `17-own-stop` | `6bf5532` | `c509a82` |

These are the names that Git gives to the two folders. A commit elsewhere on main doesn't change them.

```powershell both
git diff --stat $BASE -- compiler/m2/editions/E1 compiler/m2/editions/E2 compiler/m2/editions/E3      # nothing
Select-String -Path "$E4/*.md" -Pattern PROPOSED -CaseSensitive                                        # nothing
git rev-list --count "$BASE..HEAD"                                                                     # 17
```

## 2. The evaluator's images

`run.py` still names the two images of the old evaluator. These two digests, and that of `run.py` in `stream_reference.py`, can only be made on the PC.

```powershell pc
Py reference/ocaml/run.py build --toolchain $TOOLS --out "$W/regular"; $LASTEXITCODE           # last line 1, before it "built evaluator differs from the regular reference". Expected this once
Py reference/ocaml/run.py build --toolchain $TOOLS --out "$W/probe" --probe; $LASTEXITCODE     # last line 1, the same for the probe
Test-Path "$W/regular/evaluator.exe", "$W/regular/build.json", "$W/probe/evaluator.exe", "$W/probe/build.json"      # four times True. If not, the 1 had another cause: stop
Py "$P/tools/new_images.py" . "$W/regular" "$W/probe" --write                                  # last line: written
Py reference/ocaml/run.py build --toolchain $TOOLS --out "$W/regular2"; $LASTEXITCODE          # last line 0
Py reference/ocaml/run.py build --toolchain $TOOLS --out "$W/probe2" --probe; $LASTEXITCODE    # last line 0
Py compiler/check_pins.py; $LASTEXITCODE                                                       # last line 0
```

## 3. The tests of the images, and the last commit

```powershell pc
$U = "$W" -replace '\\', '/'; $BAD = 0; $E3 = 'compiler/m2/editions/E3/tests/run.py'
foreach ($K in 'regular2', 'probe2') { $C = "$U/$K/evaluator.exe {key} {observer} program-stdin {bytes}"; Py "$E4/tests/run.py" --set large --cmd $C; $BAD += $LASTEXITCODE; Py "$E4/tests/run.py" --set large --renamed --cmd $C; $BAD += $LASTEXITCODE }      # four times: 552 documents, 1104 runs: 1104 match ... Every run is a match
$H = (Get-FileHash "$W/regular2/evaluator.exe" -Algorithm SHA256).Hash.ToLower(); $J = (Get-FileHash "$W/probe2/evaluator.exe" -Algorithm SHA256).Hash.ToLower()
Py -I $E3 evaluator "$W/regular2/evaluator.exe" $H; $BAD += $LASTEXITCODE                      # PASS
Py -I $E3 evaluator "$W/regular2/evaluator.exe" $H renamed; $BAD += $LASTEXITCODE              # PASS, renamed
Py -I $E3 evaluator "$W/probe2/evaluator.exe" $J --probe; $BAD += $LASTEXITCODE                # PASS, probe
Py -I $E3 evaluator "$W/probe2/evaluator.exe" $J --probe renamed; $BAD += $LASTEXITCODE        # PASS, probe, renamed
Py "$D/a4_ends.py" --reference "$W/regular2/evaluator.exe"; $BAD += $LASTEXITCODE              # "failed": []
Py "$D/a4_limit.py" "$W/regular2" "$N/limit"; $BAD += $LASTEXITCODE                            # {"cases": 23, "failed": [], "twins": 3, "unseen": []}
$SUITES = (Py -c "import sys; sys.path.insert(0,'reference/ocaml'); import run; print(*run.SUITES)") -split ' '; $SUITES.Count      # 13
foreach ($S in $SUITES) { foreach ($K in 'regular2', 'probe2') { Py reference/ocaml/run.py run --build "$W/$K" --out "$W/$K-$S" --suite $S; if ($LASTEXITCODE) { "STOP $K $S"; $BAD += 1 } } }      # 26 runs, no STOP
cmd /c "py -3 -B reference/ocaml/tools/source-gate/source_gate.py --sources $W/probe2 --base $W/main-probe --ocaml-root $TOOLS > $W/gate.json"; $BAD += $LASTEXITCODE      # no row in scope. Note the number of open rows
$BAD                                                                                           # 0. Anything else: no commit
```

```powershell pc
git add reference/ocaml/run.py compiler/m2/development/stream_reference.py
git commit -q -m 'Name the two images of the evaluator of edition 4'; $LASTEXITCODE            # 0
git status --porcelain                                                                         # nothing
git diff --stat HEAD~1                                                                         # two files: stream_reference.py and run.py
```

The source gate carries more rows as an open item than before: 561 more at the last count, which is older than patch 9. **Write the new number down. The owner says yes or no to it.**

## 4. What the PC still has to run, before the push

**First these four.** Nobody has seen them end with the pinned compiler and these patches. The fourth can't run on Linux at all.

```powershell pc
foreach ($T in 'a1_offer', 'a1_rules', 'a1_jumps') { Py "$D/$T.py" "$N/$T" *> "$N/$T.txt"; "$T exit $LASTEXITCODE" }      # three times exit 0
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
Py "$D/long_rows.py" "$P/long/divides.json" "$N/divides" "$W/regular2"                          # 4 rows of divides: 142617540 and 142825658 bytes, 52013 records, end [10, 54013, 16010], ...
Py "$D/long_rows.py" "$P/long/never-divides.json" "$N/never" "$W/regular2"                      # 4 rows of never-divides: 148712769 and 148928883 bytes, 54012 records, end [11, 48010, 18011], ...
Select-String -Path "$N/divides/CONTROLS.json", "$N/never/CONTROLS.json" -Pattern 'edab29373aaaa9a3', '992db1c87d59633b', '15c363202a9d9e61', 'b570625f46f33a84' -SimpleMatch | Measure-Object | ForEach-Object Count      # 8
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

**What must be made anew:** the pins of section 2, and every compiled image and receipt that binds a runtime source or a file of the gate or of the comparers.

**Then push all eighteen commits at once**, by row 10 of [DAY.md](DAY.md).

## Order and time

The times are those of this run on Linux, four processors, two to four tests side by side. **Nobody has measured any of it on Windows.** Write the wall time into the note.

| | What | Linux | At the same time as |
|---|---|---:|---|
| 1 | section 0: pins, the old probe build, the import test | NOT RUN | nothing: a failure here ends the day |
| 2 | section 1: seventeen steps | 2 min | the old probe build |
| 3 | section 2: four builds, one after the other | NOT RUN with the pinned compiler | nothing: the tree isn't at rest |
| 4 | section 3: runs of the evaluator (set, edition 3, 26 suites, source gate) | 1 min | all of them side by side, and beside row 5: they compile nothing. Only `a4_ends` and `a4_limit` do |
| 5 | section 4: the first four | 4 min | the runs of row 4 |
| 6 | the seventeen, one after the other: each compiles, and only one build runs at a time | 6 min | the runs of row 4, and the two long rows |
| 7 | the two long rows | 1.5 min | row 6 |
| 8 | the six rows with a plan, twenty launches each | NOT RUN | nothing: they measure the stack |

So on Linux it was about a quarter of an hour of machine time without rows 1, 3 and 8.

**Only a Windows PC can show:** the pinned compiler's images; the launcher, the mapped image and the gate on a real plan; the frames and the depth of the real stack; `check_pins.py`; the source gate; the probe build; `test_a1_import.py`; and whether this page runs on PowerShell 5.1.

## Back

- **A `Step` that stopped before its commit:** `git apply --index -R "$P/patches/NAME.patch"`, then `git status --porcelain` prints nothing.
- **In section 3 before the commit:** `git checkout HEAD -- reference/ocaml/run.py compiler/m2/development/stream_reference.py`.
- **Committed steps:** first take back what isn't committed. Then `git revert --no-edit "$BASE..HEAD"` takes back all of it, the last one first, and `git diff --stat $BASE` prints nothing. Never an earlier step alone. If a revert stops, `git revert --abort` and begin this line again.
- `$WORK` can stay. Nothing in the repository points to it.

## Not part of this

- **Calls of another definition in last place**: `claude/cloud-2026-12-23-last-place-final`. Its page patch `5-page-on-fourteen` also applies after patch 17. Its other patches weren't tried on this series.
- **The price of the division:** `claude/cloud-2026-12-23-division-price`. If the owner takes it, patches 1, 2, 3, 4 and 9 change, and section 1 must be made again.
- If the owner says no to a sentence of patches 12, 13, 14 or 17: these change the same paragraph of the page, so the later ones must be made again. Don't leave one out by hand.
