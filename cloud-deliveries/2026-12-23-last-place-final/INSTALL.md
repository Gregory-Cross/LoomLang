# Installing calls in last place, for edition 4 only

PROPOSED. Nothing here is installed, and nothing here ran on Windows PowerShell 5.1 or with the pinned compiler. **The owner's yes to patch 5 comes first**: it is a sentence of edition 4's page.

Parts 1 and 2 were rehearsed line by line in PowerShell 7.7 on Linux, with other paths, on the nine and on the fourteen. On the seventeen the patches were applied with Git alone.

**When.** After the patches of edition 4 and after the commit that names the evaluator's two images, and before the freeze of edition 4. All lines are for Windows PowerShell 5.1, in the root of the repository, one line at a time. After each line look at the answer. **If it is another one than the one named, stop and go to "Back".** Hold the build slot, the run slot and the memory cap as always. `$N` is a new folder outside the repository.

No line sends the output of Git through `>` or a pipe into a file: PowerShell 5.1 would change the bytes.

| Patch | What it brings | Files, lines more, lines fewer |
|---|---|---|
| `1-last-place` | the change, for a4-pair alone. The bytes of the earlier reader | 11, 720, 134 |
| `2-room-in-driver` | the array for the arguments goes into the driver, and is filled in a way that the pinned compiler's image passes the check | 6, 45, 29 |
| `3-named-calls` | the manifest names each call that is handed over | 4, 35, 4 |
| `4-kept-tests` | tests for the sizes, for a wide call and for the driver | 3, 19, 2 |
| `5-page-on-fourteen` or `5-page` | the sentence on edition 4's page. The first on the fourteen patches of `edition-four-final` and on the **seventeen** of `edition-four-reader`, which is the newest series; the second on the nine of `edition-four` | 1, 1, 0 |
| `6-shelf` | program 14 of the shelf | 8, 669, 7 |

**Don't build images between patch 1 and patch 2.** With patch 1 alone, or with patch 1 and the earlier patch 2 or 4, GCC 16.2 makes images that the check refuses.

## 1. Fetch and check

| Line | Answer |
|---|---|
| `git status --porcelain` | nothing |
| `$BASE = git rev-parse HEAD; $BASE` | 40 characters. Write them down |
| `$N = 'C:\LoomBuild\last-place'; New-Item -ItemType Directory $N \| Out-Null; $LASTEXITCODE` | no red line |
| `git fetch origin claude/cloud-2026-12-23-last-place-final; $LASTEXITCODE` | `0` in the last line |
| `git -c core.autocrlf=false archive --format=zip -o "$N\d.zip" FETCH_HEAD cloud-deliveries/2026-12-23-last-place-final; $LASTEXITCODE` | `0` |
| `Expand-Archive "$N\d.zip" "$N\d"; $P = "$N\d\cloud-deliveries\2026-12-23-last-place-final"; (Get-ChildItem "$P\patches\*.patch").Count` | `7` |
| `Get-Content "$P\patches\SHA256SUMS" \| ForEach-Object { $h, $f = $_ -split '\s+'; (Get-FileHash "$P\patches\$f" -Algorithm SHA256).Hash -eq $h }` | seven times `True` |
| `$PAGE = '5-page-on-fourteen'` on fourteen or seventeen patches, `$PAGE = '5-page'` on the nine | nothing |

## 2. The patches

| Line | Answer |
|---|---|
| `git apply --index "$P\patches\1-last-place.patch"; $LASTEXITCODE` | `0` |
| `git diff --cached --shortstat` | `11 files changed, 720 insertions(+), 134 deletions(-)` |
| `git commit -q -m "Hand calls of another definition in last place over, for a4-pair"; $LASTEXITCODE` | `0` |
| `git apply --index "$P\patches\2-room-in-driver.patch"; $LASTEXITCODE` | `0` |
| `git diff --cached --shortstat` | `6 files changed, 45 insertions(+), 29 deletions(-)` |
| `git commit -q -m "Put the array for a group's arguments into its driver"; $LASTEXITCODE` | `0` |
| `git apply --index "$P\patches\3-named-calls.patch"; $LASTEXITCODE` | `0` |
| `git diff --cached --shortstat` | `4 files changed, 35 insertions(+), 4 deletions(-)` |
| `git commit -q -m "Name each call that is handed over in the manifest"; $LASTEXITCODE` | `0` |
| `git apply --index "$P\patches\4-kept-tests.patch"; $LASTEXITCODE` | `0` |
| `git diff --cached --shortstat` | `3 files changed, 19 insertions(+), 2 deletions(-)` |
| `git commit -q -m "Keep tests for the sizes of calls that are handed over"; $LASTEXITCODE` | `0` |
| `git apply --index "$P\patches\$PAGE.patch"; $LASTEXITCODE` | `0` |
| `git diff --cached --shortstat` | `1 file changed, 1 insertion(+)` |
| `git commit -q -m "Say on edition 4's page what a compiled program may do with a call in last place"; $LASTEXITCODE` | `0` |
| `git apply --index "$P\patches\6-shelf.patch"; $LASTEXITCODE` | `0` |
| `git diff --cached --shortstat` | `8 files changed, 669 insertions(+), 7 deletions(-)` |
| `git commit -q -m "Add a machine with three states to the shelf, for edition 4"; $LASTEXITCODE` | `0` |
| `git rev-list --count "$BASE..HEAD"` | `6` |
| `git diff --stat $BASE HEAD -- compiler/m2/editions/E1 compiler/m2/editions/E2 compiler/m2/editions/E3` | nothing |
| `git rev-parse HEAD:compiler/m2/runtime/a1_runtime.c HEAD:compiler/m2/machine/calls.py HEAD:compiler/m2/machine/check_image.py HEAD:compiler/m2/machine/a1_bundle.py` | four lines that begin with `c16c91c3c6`, `8264ee6193`, `e5bccb7a97`, `70be89daa0` |

If each commit is made by the manifest tool of the team, use that in place of the `git commit` lines.

## 3. Tests on the PC

Each line writes into a new folder and ends with the exit. `cmd /c` keeps the bytes of the output as they are.

| Line | Answer |
|---|---|
| `$D = 'compiler\m2\development'` | nothing |
| `py -3 -B compiler\check_pins.py; $LASTEXITCODE` | `0` |
| `cmd /c "py -3 -B $D\plan_runs.py > $N\plan.txt 2>&1"; $LASTEXITCODE; Get-Content "$N\plan.txt" -Tail 1` | `0`, then `plan runs: pass` |
| `cmd /c "py -3 -B $D\a1_frames.py $N\frames > $N\frames.txt 2>&1"; $LASTEXITCODE` | `0` |
| `cmd /c "py -3 -B $D\a1_hand.py $N\hand > $N\hand.txt 2>&1"; $LASTEXITCODE; Select-String '"failed": 0' "$N\hand.txt" -Quiet` | `0`, `True`. 101 starts, 404 runs, 24 twins, and the wrong texts, each refused. **This is the test that matters most:** the start `wide` shows what the pinned compiler does with a call of 12 arguments |
| `foreach ($t in 'a1_offer','a1_jumps','a1_rules','a1_compared','a1_deep','a4_set','a4_compared','a4_ends','a4_limit') { if (Test-Path "$D\$t.py") { cmd /c "py -3 -B $D\$t.py $N\$t > $N\$t.txt 2>&1"; "$t $LASTEXITCODE" } }` | each name with `0`. `a4_limit` isn't there with the nine |
| `foreach ($t in 'call_shapes','arm_shapes','rule_shapes','choice_shapes') { cmd /c "py -3 -B $D\$t.py > $N\$t.txt 2>&1"; "$t $LASTEXITCODE" }` | each name with `0` |
| `py -3 -B examples\run.py all --evaluator "$W\regular2\evaluator.exe"` | 28 lines, each ends with `MATCH`. `$W` is the folder of edition 4's installation with the new evaluator |

## 4. What must be measured with the pinned compiler

None of this can be done with public files alone, since each needs a plan of the PC. NOT RUN.

| # | What | Expected |
|---|---|---|
| 1 | The two-step build (`a1_bundle.py SOURCE OUT production`, measure, again with `--frame` for each function, the drivers `group_N` too, and `--fill-frame 0`) and `check_image.py`, both modes, for the starts `pass-on`, `waits`, `by-rules`, `entry-in-it`, `at-the-limit`, `widens` and `wide` of `a1_hand.json` | MATCH. The same frames in both steps, each below 4,000 |
| 2 | `hands` in the manifest of `pass-on` | `[["definition_1",17,"f.n8","g"],["definition_2",23,"g.n0","f"]]` |
| 3 | A manifest of an edition 3 image without such a change, against one from before | the same members, no `hands` |
| 4 | The frames that `stack_report.report` gives, against those of the reader of the image, for these seven | equal, the drivers too |
| 5 | One image of each older profile and mode, before and after | the same object code |
| 6 | The images of 1, 20 runs each, both observers | the evaluator's stream, exit 0. `at-the-limit` ends with a result |
| 7 | 300,000 turns: the starts of `tools/long.py` (`two`, `five`, `machine`) | the bytes and SHA-256 of [results/long.jsonl](results/long.jsonl), and as much memory as at 3,000 turns |
| 8 | Program 14 of the shelf, both inputs, as an image | `truth.0(⟨⟩)` and `truth.1(⟨⟩)`, the evaluator's stream |

**What must be made anew:** every compiled image and every receipt that binds a runtime source, `calls.py`, `arms.py`, `a1_bundle.py` or `check_image.py`. The object code of older editions stays, but the digests of these sources change.

## Back

| When | Line | Answer |
|---|---|---|
| a patch is applied and not committed | `git apply --index -R "$P\patches\NAME.patch"; git status --porcelain` | nothing |
| after commits, none of them pushed or all of them | `git revert --no-edit "$BASE..HEAD"; git diff --stat $BASE` | the last line prints nothing |

Always go back over all six. Patch 1 must not stay without patch 2.
