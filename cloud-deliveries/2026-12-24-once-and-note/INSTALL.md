# Installing the faster record, and the note

PROPOSED. For **Windows PowerShell 5.1**, after the freeze of edition 4 and after the day after. **Two patches that don't need each other.** The first, `2-format-once`, changes no output and needs no decision. The second, `1-run-note`, needs the owner's yes; without it leave out section 2.

- Run every block in the root of the repository, in one window, in this order. Behind `#` stands what must be seen. **If anything else is seen, stop** and go to "Back".
- Blocks marked `both` ran from this page on Linux with PowerShell 7.4, arguments handed over as 5.1 does. Blocks marked `pc` are **NOT RUN** by anybody. No block has run on PowerShell 5.1.
- Hold the build slot, the run slot and the memory cap as AGENTS.md says. `Step` commits by itself: if the team's commit tool must do it, take `git commit` out of it.
- Never send the output of Git through `>` or a pipe into a file.

## 0. Fetch and check

```powershell both
$BRANCH = 'claude/cloud-2026-12-24-once-and-note'
$DIR = 'cloud-deliveries/2026-12-24-once-and-note'
$env:PYTHONUTF8 = '1'
$env:GIT_CONFIG_COUNT = '1'; $env:GIT_CONFIG_KEY_0 = 'core.autocrlf'; $env:GIT_CONFIG_VALUE_0 = 'false'
if (-not $WORK) { $WORK = 'C:\LoomBuild\once' }                      # a new folder outside the repository, without spaces
if (-not $PYTHON) { $PYTHON = 'py.exe', '-3' }
function Py { $global:LASTEXITCODE = 99; $X = @($PYTHON | Select-Object -Skip 1) + '-B' + $args; & @($PYTHON)[0] @X }
Py --version                                                          # Python 3.12 or later
git status --porcelain                                                # nothing
$BASE = git rev-parse HEAD; $BASE                                     # 40 characters: write them down
New-Item -ItemType Directory $WORK | Out-Null
git fetch -q origin $BRANCH; $LASTEXITCODE                            # 0
$A = git rev-parse FETCH_HEAD; $A                                     # 40 characters: write them down
git archive --format=zip -o "$WORK/d.zip" $A $DIR; $LASTEXITCODE      # 0
Expand-Archive "$WORK/d.zip" "$WORK/d"
$P = "$WORK/d/$DIR"
Get-Content "$P/patches/SHA256SUMS" | ForEach-Object { $H, $F = $_ -split '\s+', 2; if ((Get-FileHash "$P/patches/$F" -Algorithm SHA256).Hash -eq $H) { "OK $F" } else { "WRONG $F" } }      # twice OK
function Names { ('machine', 'runtime', 'integration' | ForEach-Object { git rev-parse --short=7 "HEAD:compiler/m2/$_" }) -join ' ' }
Names                                                                 # a2db4bd e91b943 d90c98a
```

**If the last line prints other names,** somebody changed the runtime, the bundler or the child after `last-form`. Stop: then the patches must be fitted and all checks of this branch run again. (A new file in `machine` alone, such as LAYOUT.md of the series for the day after, changes the first name and harms nothing: `git diff --stat` of that folder against the freeze shows it. The names in the table below then differ in the first place too.)

```powershell pc
$N = "$WORK/n"; New-Item -ItemType Directory $N | Out-Null
$M = "$WORK/m"; git clone -q . $M; git -C $M checkout -q $BASE; $LASTEXITCODE          # 0. A second clone keeps the tree before the patches
$EV = 'C:\LoomBuild\four\w\regular2\evaluator.exe'; Test-Path $EV                      # True: the evaluator of edition 4, from its install
```

```powershell both
function Step($Name, $Message, $Tests) {
  if (git status --porcelain) { "STOP: the tree isn't clean, $Name was not begun"; return }
  git apply --index "$P/patches/$Name.patch"; if ($LASTEXITCODE) { "STOP: $Name doesn't apply"; return }
  git diff --cached --check; if ($LASTEXITCODE) { "STOP: white space in $Name"; return }
  foreach ($Test in $Tests) { $Words = $Test -split ' '; Py @Words *> "$WORK/last.txt"; if ($LASTEXITCODE) { Get-Content "$WORK/last.txt" -Tail 5; "STOP before the commit of ${Name}: $Test"; return } }
  git commit -q -m $Message; if ($LASTEXITCODE) { "STOP before the commit of ${Name}: git commit"; return }; if (git status --porcelain) { "STOP: $Name IS committed, but the tree isn't clean"; return }
  "committed $Name $(Names)"
}
$D = 'compiler/m2/development'
$QUICK = "$D/plan_runs.py trees", "$D/plan_runs.py kept", "$D/writer_refusal.py", "$D/stream_compare_test.py", "$D/broken_off_test.py", 'compiler/m2/integration/p2_e4_test.py'
```

## 1. The faster record

```powershell both
Step '2-format-once' 'Format what the line of a stop and the line of a payment share once and not twice' $QUICK      # committed 2-format-once a2db4bd cbc2274 d90c98a
```

```powershell pc
Py "$P/tools/same_text.py" once $M . "$N/same-1"; $LASTEXITCODE                       # a3a-pair, a3b-pair and a4-pair differ, ten profiles are the same; "as expected 13 profiles, both modes", 0
Py "$D/a1_once.py" --reference $EV; $LASTEXITCODE                                      # {"failed": []}, 0
Py "$D/a1_once.py" "$N/a1_once"; $LASTEXITCODE                                         # "twins": 4, "missed": [], "failures": 0, then 0
foreach ($T in 'a4_storage', 'a1_log', 'a1_case', 'a1_form', 'a1_hand', 'a1_offer', 'a1_rules', 'a1_jumps', 'a4_set', 'a4_compared', 'a4_ends', 'e3_gaps', 'a1_deep', 'a1_frames', 'profile_names', 'a1_order', 'a1_kinds', 'a1_analysis', 'a1_compared', 'e3_offer', 'e3_shared', 'e3_stops', 'runtime_finds') { Py "$D/$T.py" "$N/$T" *> "$N/$T.txt"; "$T exit $LASTEXITCODE" }      # 23 times exit 0
Get-Content "$N/a4_set.txt" -Tail 1                                                    # "match": 2688, "incomplete": 12, "refused": 730, "no image": 24, "only reported": 126, "failed": []
Py "$D/test_a1_import.py"; $LASTEXITCODE                                               # last line 0
Py compiler/check_pins.py; $LASTEXITCODE                                               # last line 0
```

The first four of the 23 carry most weight here: refused storage, the longest record, and the planted failures at a certain *growth* of a line. A part that is copied grows a line in fewer steps, so a number there could have needed a change. On Linux none did.

**Then, each with a plan (NOT RUN, and no command for it stands in the public repository):** build again and check the images of editions 3 and 4 that are kept with a receipt, both modes; one recursive start of each edition, one call below, at and above its limit; the two long rows, with their frozen digests. The limit on open calls must be the *same number* as before: the frames of the program's own functions don't change. Frames that do change are those of the runtime, by less than 200 bytes each (mingw: `event_step` 1,040 to 1,232).

## 2. The note, only with the owner's yes

```powershell both
Step '1-run-note' 'Add a command that runs a program without its record and leaves a note that says so' $QUICK      # committed 1-run-note 33d9a7c e1bc880 d0e620c
```

```powershell pc
$M2 = "$WORK/m2"; git clone -q . $M2; git -C $M2 checkout -q HEAD~1; $LASTEXITCODE     # 0: the tree before this patch
Py "$P/tools/same_text.py" note $M2 . "$N/same-2"; $LASTEXITCODE                      # all 13 the same; "as expected 13 profiles, both modes", 0
foreach ($T in 'a1_once', 'a1_offer', 'a4_ends') { Py "$D/$T.py" "$N/$T-2" *> "$N/$T-2.txt"; "$T exit $LASTEXITCODE" }      # three times exit 0
Py compiler/check_pins.py; $LASTEXITCODE                                               # last line 0
```

The command itself and its test `compiler/run_note_test.py` run on Linux only (WSL will do: `python3 compiler/run_note_test.py ../nt --evaluator ../loom-linux/evaluator`, last line `all right`, 10 s).

**Push** both commits together, or the first alone.

## Which digests change

| | `2-format-once` | `1-run-note` |
|---|---|---|
| Digests **in the repository** | none. I looked for the SHA-256 (LF and CRLF) and the Git name of each changed file in every file of the tree. `check_pins.py` has the last word; it can't finish on Linux | none, the same way |
| Text of the units, so `sources` in every manifest | `a1.h`, `a1_records.c`: **every edition**, 1 and 2 too, though their machine code stays the same | the same two and `child.c`, `a1_runtime.c`, `a1_analysis.h`, `a1_case.h`, `a1_rules.h`: every edition |
| Images | **all of editions 3 and 4 are new**; those of 1 and 2 stay | none, if the linker writes no time into them |
| Receipts, plans, the gate's bindings outside the repository | all that name one of those units, or an image of edition 3 or 4 | all that name one of those units, `a1_bundle.py` or `child.c` |
| Frozen answers, evaluator, Lean text | none | none |

**So install both on one day if both are wanted:** each makes all receipts new, and two days cost twice.

## How long

The Linux times are measured (4 processors, three tests side by side). **Nobody has measured anything on Windows; the last column is a guess (INFERENCE)** from one build at a time and slower starts of programs.

| | Linux | Windows, guess |
|---|---:|---:|
| Section 0 and the two `Step` | 1 min | 5 min |
| `same_text.py`, twice | 1 min | 5 min |
| `a1_once.py` (10,748 runs, few builds) | 0.5 min | 5 to 10 min |
| the 23 kept tests | 5 min; 12 min one after the other | 30 to 45 min |
| the rows with a plan, and new receipts | NOT RUN | not guessed: whoever has the maker of plans knows it |

About an hour without the rows with a plan.

## Back

- **A `Step` that stopped before its commit:** if it said "doesn't apply", nothing has changed. Else `git apply --index -R "$P/patches/NAME.patch"`; then `git status --porcelain` prints nothing.
- **Committed:** `git revert --no-edit "$BASE..HEAD"`; then `git diff --stat $BASE` prints nothing. The first patch can stay when the second is taken back.
- **A second try of a line that makes a folder:** first rename the old folder. No tool here writes into a folder that exists.
