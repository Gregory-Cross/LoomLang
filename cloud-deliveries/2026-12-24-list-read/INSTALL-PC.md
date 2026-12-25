# Install on the PC, with all nine yes

PROPOSED. For **Windows PowerShell 5.1** with 16 GB of memory, about 6 free. **On Windows all of it is NOT RUN.** The blocks marked `both` ran from this page with PowerShell 7.4 on Linux, against a copy of the repository. This page takes the place of [the list's INSTALL.md](https://github.com/Gregory-Cross/LoomLang/blob/e2562bc2b876da2b99ac0c9ecbe8cf859327e243/cloud-deliveries/2026-12-24-whole-list/INSTALL.md) for this one case. That page stays the place to look when something differs.

- One window, the blocks in order. Behind `#` stands what must be seen. **Anything else: stop.**
- Hold the build slot, the run slot and the memory cap as AGENTS.md says. One Lean at a time: no second window.
- Never send Git's output through `>` or a pipe into a file.

## 0. Fetch

Stand in the root of the repository, on main.

```powershell both
if (-not $WORK) { $WORK = 'C:\LoomBuild\whole' }                      # a new folder outside the repository, without spaces
if (-not $PY) { $PY = 'py', '-3' }
function Py { $global:LASTEXITCODE = 99; $X = @($PY | Select-Object -Skip 1) + '-B' + $args; & @($PY)[0] @X }
$env:PYTHONUTF8 = '1'
$OLD = '245002522a91d8e6eb3c36109ffcab9914420c83'
$REPO = (Get-Location).Path
git status --porcelain                                                # nothing
(git rev-parse HEAD) -eq $OLD                                         # True
New-Item -ItemType Directory $WORK | Out-Null
git fetch -q origin claude/cloud-2026-12-24-whole-list; $LASTEXITCODE # 0
$LIST = 'e2562bc2b876da2b99ac0c9ecbe8cf859327e243'                    # the state that was checked, whatever the branch says later
git archive --format=zip -o "$WORK/d.zip" $LIST cloud-deliveries/2026-12-24-whole-list; $LASTEXITCODE       # 0
Expand-Archive "$WORK/d.zip" "$WORK/d"
$P = "$WORK/d/cloud-deliveries/2026-12-24-whole-list"
git fetch -q origin claude/cloud-2026-12-24-list-read; $LASTEXITCODE  # 0
git archive --format=zip -o "$WORK/m.zip" FETCH_HEAD cloud-deliveries/2026-12-24-list-read; $LASTEXITCODE   # 0
Expand-Archive "$WORK/m.zip" "$WORK/m"
$M = "$WORK/m/cloud-deliveries/2026-12-24-list-read"
```

If the second line says False, main has moved. Then the trees below don't hold; `apply.py` itself stops if a file that it needs has changed.

## 1. Put the list in, into a new clone

The commits carry the name and address that Git is set to, and **a push makes them public**. So take those that main already has:

```powershell both
$env:GIT_AUTHOR_NAME = git log -1 --format=%an; $env:GIT_COMMITTER_NAME = $env:GIT_AUTHOR_NAME
$env:GIT_AUTHOR_EMAIL = git log -1 --format=%ae; $env:GIT_COMMITTER_EMAIL = $env:GIT_AUTHOR_EMAIL
Py "$P/apply.py" $REPO "$WORK/after" --yes all; $LASTEXITCODE          # the second line: that name; the last: "All in, ..."; then 0
Set-Location "$WORK/after"
git rev-parse "HEAD^{tree}"                                           # 427fef256d97f7ba16ae2801b0e7965c94212d67   (with the quotation marks)
```

## 2. The eight mends

33 is needed; 34 to 40 are the mends of words and two kept tests. To leave one out, take it from the list; then the last tree is another.

```powershell both
foreach ($N in '33-judge-22-fitted', '34-a-what-is-proved', '35-b-sums', '36-c-not-seconds', '37-d-our-word', '38-e-only-files-read', '39-f-six-sentences', '40-g-two-kept-tests') {
  git apply --index "$M/patches/$N.patch"; if ($LASTEXITCODE) { "STOP at $N"; break }
  git commit -q -F "$M/patches/$N.msg"; if ($LASTEXITCODE) { "STOP at $N"; break }; "in: $N" }      # eight times "in:"
git status --porcelain                                                # nothing
git rev-parse "HEAD^{tree}"                                           # 919304a504a167a2909d2df6d7c440420944429a
Py "$M/checks/frozen.py" "$WORK/after"; $LASTEXITCODE                 # "41 comparisons, 0 differ", 0
```

## 3. Quick tests, a few minutes

`$EV` is the built evaluator of edition 4. Look the path up, if this isn't it.

```powershell pc
$EV = 'C:\LoomBuild\four\w\regular2\evaluator.exe'; Test-Path $EV     # True
```

```powershell both
foreach ($E in 'E3', 'E4') { Set-Location "$WORK/after/reference/lean/$E"; Py checks/pins.py; $LASTEXITCODE; Py checks/quotes.py; $LASTEXITCODE }      # four times 0
Py checks/edition3.py; $LASTEXITCODE                                  # "... nothing is new", 0
Set-Location "$WORK/after"
$OUT = Py examples/run.py all --evaluator $EV; $LASTEXITCODE          # 0
@($OUT | Where-Object { $_ -match '\| MATCH$' }).Count; $OUT.Count    # 64, 64
Py examples/run_test.py; $LASTEXITCODE                                # "0 wrong", 0
Py compiler/m2/development/a1_once.py --reference $EV; $LASTEXITCODE  # {"failed": []}, 0
Py compiler/m2/development/layout_writer_test.py; $LASTEXITCODE       # "0 wrong", 0
Py compiler/m2/development/layout_writer_test.py --faults; $LASTEXITCODE     # "20 of 20 slips noticed", 0; two minutes
```

## 4. The proofs

**Not the short way of the list's page:** four threads took 8 GB there, and four checks side by side 12 GB. On this PC everything goes one after the other, with one thread. The largest here is 2.7 GB for the build (22 minutes on Linux with other work beside it) and 3.9 GB for the last check.

```powershell pc
"{0:N1} GB free" -f ((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory / 1MB)      # 4.5 or more, else close something first
$env:LEAN_NUM_THREADS = '1'
Set-Location "$WORK/after/reference/lean/E4-shelf"
Get-ChildItem .. -Directory | ForEach-Object { Test-Path "$($_.FullName)/.lake" }            # four times False: so it is from nothing
lake build Shelf4 LoomE4.Decode Shelf.Pell.ShelfAudit Shelf4.Network.Pins Shelf; $LASTEXITCODE      # 0
Set-Location ../E3;       Py checks/build.py; $LASTEXITCODE           # "kernel again: 36 files passed, from nothing; 3115 proofs", 0
Py checks/false.py; $LASTEXITCODE                                     # "29 of 29", 0
Py checks/texts.py; $LASTEXITCODE                                     # "hostile texts: 90 of 90", 0
Set-Location ../E4;       Py checks/build.py; $LASTEXITCODE           # "65 files passed", 7038 proofs, 0
Set-Location ../E3-shelf; Py checks/check.py; $LASTEXITCODE           # "129 files passed", 6658 proofs, 0; needs 3.8 GB
Set-Location ../E4-shelf; Py checks/check.py; $LASTEXITCODE           # "fingerprints: 168 theorems, 0 moved", "276 files passed", 12369 proofs, 0; needs 3.9 GB
```

The `--fresh` of the list's page adds nothing here, since the clone had no compiled file. The planted faults in the proofs ran on Linux; on the PC they can wait.

## 5. The compiled side, only possible on the PC

Step 29 gives every image of editions 3 and 4 new bytes.

```powershell pc
Set-Location "$WORK/after"; $D = 'compiler/m2/development'; $N = "$WORK/n"; New-Item -ItemType Directory $N | Out-Null
Py "$D/a1_once.py" "$N/a1_once"; $LASTEXITCODE                        # "twins": 4, "missed": [], "failures": 0; 0
foreach ($T in 'a4_storage', 'a1_log', 'a1_case', 'a1_form', 'a1_hand', 'a1_offer', 'a1_rules', 'a1_jumps', 'a4_set', 'a4_compared', 'a4_ends', 'e3_gaps', 'a1_deep', 'a1_frames', 'profile_names', 'a1_order', 'a1_kinds', 'a1_analysis', 'a1_compared', 'e3_offer', 'e3_shared', 'e3_stops', 'runtime_finds') { Py "$D/$T.py" "$N/$T" *> "$N/$T.txt"; "$T exit $LASTEXITCODE" }      # 23 times exit 0
Py "$D/test_a1_import.py"; $LASTEXITCODE                              # 0
Py compiler/check_pins.py; $LASTEXITCODE                              # 0
```

Then the images with a receipt and the rows with a plan, as [once-and-note's page](https://github.com/Gregory-Cross/LoomLang/blob/dced06855e513742e2c4392ef7350dc59cb250b2/cloud-deliveries/2026-12-24-once-and-note/INSTALL.md) says. There is no command for that in the public repository.

**If this doesn't fit the day, nothing of the owner's nine can go in either:** `apply.py --until 28` leaves out all pages, since they stand on the whole series.

## 6. Take it over

```powershell both
Set-Location $REPO
if ((git rev-parse HEAD) -ne $OLD -or (git branch --show-current) -ne 'main' -or (git status --porcelain)) { 'STOP: not on main, or main has moved, or it is not clean' }
else { git fetch -q "$WORK/after" whole-list; $LASTEXITCODE; git merge --ff-only -q FETCH_HEAD; $LASTEXITCODE }      # 0, 0
git rev-parse "HEAD^{tree}"; git status --porcelain                   # 919304a504a167a2909d2df6d7c440420944429a, and nothing
```

## Back

Before the merge there is nothing to undo: the repository is untouched. For a second try take another `$WORK`.

**After the merge, not pushed:**

```powershell both
if ((git rev-parse "HEAD^{tree}") -eq '919304a504a167a2909d2df6d7c440420944429a') { git reset --keep $OLD; $LASTEXITCODE } else { 'STOP: something else stands on top' }      # 0
git rev-parse "HEAD^{tree}"; git status --porcelain                   # 2c4b63586b7dad5b4e93770966c71447fa269092, and nothing
```

**After a push** never reset. One commit takes all of it back, and main keeps its history:

```powershell both
git revert --no-commit "$OLD..HEAD"; $LASTEXITCODE                    # 0
git commit -q -m 'Take the whole list back'; $LASTEXITCODE            # 0
git diff --stat $OLD; git status --porcelain                          # nothing at all
```

If somebody has committed on top of it, write that last commit of the list in place of `HEAD`; then the last line shows only what came later. The compiled images of the time before must go back too, with their receipts.

**At the end** close the window, or the name for the commits stays set in it: `Remove-Item Env:GIT_AUTHOR_NAME, Env:GIT_AUTHOR_EMAIL, Env:GIT_COMMITTER_NAME, Env:GIT_COMMITTER_EMAIL, Env:LEAN_NUM_THREADS`.
