# Install the shelf, the faster evaluator and the proofs

Twelve commits on `main`, made in a fresh clone and pushed at the end in one go. **Nothing is public and nothing of yours changes before step 11.** Until then you can close the window, delete the folder `$W` and begin again.

| Commits | What | Tree after the last of them |
|---|---|---|
| 01 to 05 | loop page, second set of tests, program 14, two sets of small corrections | `673ff5ada4323424b9adb7610b807832edfc6810` |
| 06 | faster evaluator, 8 patches | another on your PC: it holds the digests of the two images that you build |
| 07 to 11 | proofs about programs 09 and 10 | another, for the same reason |
| 12 | one sentence about them on the front page | another. This commit can be left out |

**The owner must have said yes** to these three before you begin: the new folder `reference/lean/E3-shelf`; the sentence of commit 12; the 2,971 rows of the source gate (step 6).

**How to use this page.** Windows PowerShell 5.1, in the console, not in the ISE. Copy one grey block at a time and wait until it has finished. What it must print stands behind `#`, or below the block. "nothing" means that no line comes. **If you see something else, stop** and look at [When a step fails](#when-a-step-fails). Red text alone is no failure. Never add `2>&1`.

**NOT RUN: Windows.** SOURCE: every block was run from this page on Linux, in PowerShell 7.5 with the argument passing of 5.1. What needs the PC had a stand-in there: the two native images, the runner of the 13 suites, and in `check_pins.py` the files outside the repository.

**Time** (INFERENCE from Linux): about half an hour, most of it waiting. See [Time](#time).

## 1. Open a window

Paste this block first. If you ever need a new window: paste it again, with the same changes if you changed a line of it, then `Set-Location "$W\repo"`, and go on with the block where you were, from its first line.

```powershell
$W = 'C:\LoomBuild\three-1'
$P = "$W\d\cloud-deliveries\2026-12-23-three-installs\p"
$Base = '875e89adacfd5bb1d9f25c46ac66f5e5d81348d2'
$Tool = $env:LOOM_OCAML_TOOLCHAIN
$New = "$Base..HEAD"; $T = 'compiler/m2/editions/E3/tests/run.py'
$E = "$W\2-regular\evaluator.exe"; $B = "$W\2-probe\evaluator.exe"
Remove-Item Env:GIT_AUTHOR_*, Env:GIT_COMMITTER_* -ErrorAction SilentlyContinue
$env:PYTHONUTF8 = '1'; $env:PYTHONDONTWRITEBYTECODE = '1'; $env:LEAN_NUM_THREADS = '1'
function Put($k) {
  foreach ($f in Get-ChildItem "$P\$k-*.patch" | Sort-Object Name) { git apply --index $f.FullName; if ($LASTEXITCODE) { throw "STOP at $($f.Name)" } }
}
function Commit($k) {
  git commit -q -F "$P\$k.msg"; if ($LASTEXITCODE) { throw "STOP at commit $k" }
  "$k $(git rev-parse 'HEAD^{tree}')"
}
```

It prints nothing.

## 2. Is everything there?

```powershell
Test-Path $W                                                # False
Test-Path "$Tool\ocaml\bin"                                 # True
py -3 -c "import sys; print(sys.version_info >= (3, 12))"   # True
(Get-Command lake).Name                                     # lake.exe
```

## 3. Clone, and fetch the patches

```powershell
New-Item -ItemType Directory $W | Out-Null                  # nothing
git clone -q --branch main https://github.com/Gregory-Cross/LoomLang.git "$W\repo"      # nothing
Set-Location "$W\repo"
git rev-parse HEAD                                          # 875e89adacfd5bb1d9f25c46ac66f5e5d81348d2
git archive --format=zip -o "$W\d.zip" origin/claude/cloud-2026-12-23-three-installs cloud-deliveries/2026-12-23-three-installs/p      # nothing
Expand-Archive "$W\d.zip" "$W\d"                            # nothing
(Get-FileHash "$P\SHA256SUMS").Hash                         # 7E942DF8BCB2C6E020D93A176866C839F6B459EE24215CD8EB423C8B5DD238EB
Get-Content "$P\SHA256SUMS" | ForEach-Object { $h, $n = $_ -split '  ', 2; if ((Get-FileHash "$P\$n").Hash -eq $h) { 'OK' } else { "BAD $n" } } | Group-Object | ForEach-Object { "$($_.Count) $($_.Name)" }      # 34 OK
```

Another answer to `git rev-parse HEAD`: `main` has moved. See [When a step fails](#when-a-step-fails), first row.

## 4. Name and address for the commits

A clone doesn't know the name and address of your team's repository. Git would silently take those of the whole computer, perhaps a private address, and all twelve commits become public. So you type both here. This shows what the last commits of `main` have; take one of these pairs:

```powershell
git log -5 --format='%an | %ae' | Sort-Object -Unique
```

Now two blocks **one by one**. Each asks a question; type the answer without quotes and press Enter.

```powershell
$Name = Read-Host 'Name for the commits'
```

```powershell
$Mail = Read-Host 'Address for the commits'
```

```powershell
foreach ($who in 'user', 'author', 'committer') { git config "$who.name" $Name; git config "$who.email" $Mail }      # nothing
git config user.useConfigOnly true                          # nothing
git config commit.gpgsign false                             # nothing. A signature can hold an address too
git var GIT_AUTHOR_IDENT                                    # your name, your address in < >, two numbers
git var GIT_COMMITTER_IDENT                                 # the same
foreach ($v in 'GIT_AUTHOR_IDENT', 'GIT_COMMITTER_IDENT') { @(git log $Base --format='%ae%n%ce') -ccontains ((git var $v) -replace '^.*<(.*)>.*$', '$1') }      # True, True
```

`True` means: the address that Git will use is in the public history already. **With `False`, don't go on**: paste the two questions and this block again.

## 5. The shelf: commits 01 to 05

```powershell
foreach ($k in '01', '02', '03', '04', '05') { Put $k; Commit $k }
```

```text
01 522545150eb5c99ceba7f7c3f33bfc9110cf456c
02 86a27cbc4c8524303d2d34c193064c464967ff97
03 b3598b1618227e3ba6f905a1831a43b93abe30e5
04 4f1d8b686ae0b29f511f557f64b8c7a9b5355052
05 673ff5ada4323424b9adb7610b807832edfc6810
```

```powershell
py -3 -B compiler\check_pins.py | Out-Null; $LASTEXITCODE   # 0
```

## 6. The evaluator: build, write the digests, build again

**Take the build slot and the run slot**, as your team does it, and keep them until the page says that they are free. If you stop, give them back. Five images are built, one after another.

First the old probe image. The source gate needs it, and after the patches it can't be built any more.

```powershell
py -3 -B reference/ocaml/run.py build --toolchain $Tool --out "$W\0-probe" --probe; $LASTEXITCODE      # a path, then 0
Put '06'                                                    # nothing
git write-tree                                              # 6ac6fcc8c55f276d82aa39536ddc0d48d44f7cca
```

Now the first pair of new images. **Both builds must end with an error this once**, because nobody has written down their digests yet.

```powershell
py -3 -B reference/ocaml/run.py build --toolchain $Tool --out "$W\1-regular"; $LASTEXITCODE            # built evaluator differs from the regular reference. ..., then 1
py -3 -B reference/ocaml/run.py build --toolchain $Tool --out "$W\1-probe" --probe; $LASTEXITCODE      # built evaluator differs from the probe reference. ..., then 1
```

`pin.py` writes the digests into two files.

```powershell
py -3 -B "$P\pin.py" "$W\1-regular" "$W\1-probe"            # four lines: regular, probe, run.py, written
git diff --stat | Select-Object -Last 1                     # 2 files changed, 3 insertions(+), 3 deletions(-)
```

**Build both a second time. Never skip this**: only the second pair shows that the digests are right.

```powershell
py -3 -B reference/ocaml/run.py build --toolchain $Tool --out "$W\2-regular"; $LASTEXITCODE            # a path, then 0
py -3 -B reference/ocaml/run.py build --toolchain $Tool --out "$W\2-probe" --probe; $LASTEXITCODE      # a path, then 0
py -3 -B compiler\check_pins.py | Out-Null; $LASTEXITCODE   # 0
py -3 -B reference/ocaml/tools/source-gate/source_gate.py --sources "$W\2-probe" --base "$W\0-probe" --ocaml-root $Tool | Set-Content "$W\gate.json"; $LASTEXITCODE      # 0
py -3 -c "import json, sys; d = json.load(open(sys.argv[1])); print(d['in_scope_count'], d['open_item_count'])" "$W\gate.json"      # 0 2971
```

## 7. Test the evaluator, then commit 06

```powershell
$HE = (Get-FileHash $E).Hash.ToLower(); $HB = (Get-FileHash $B).Hash.ToLower()
py -3 -I -B reference/ocaml/tests/kept.py $E | Select-Object -Last 1                     # PASS
py -3 -I -B $T evaluator $E $HE | Select-Object -Last 1                                  # PASS
py -3 -I -B $T evaluator $E $HE renamed | Select-Object -Last 1                          # PASS, renamed
py -3 -I -B $T evaluator $B $HB --probe | Select-Object -Last 1                          # PASS, probe
py -3 -I -B $T evaluator $B $HB --probe renamed | Select-Object -Last 1                  # PASS, probe, renamed
```

```powershell
$suites = (py -3 -B -c "import sys; sys.path.insert(0, 'reference/ocaml'); import run; print(*run.SUITES)") -split ' '; $suites.Count      # 13
foreach ($kind in 'regular', 'probe') { foreach ($one in $suites) { py -3 -B reference/ocaml/run.py run --build "$W\2-$kind" --out "$W\s-$kind-$one" --suite $one | Out-Null; if ($LASTEXITCODE) { "FAILED $kind $one" } } }      # nothing
(Get-ChildItem -Directory "$W\s-*").Count                   # 26
```

```powershell
git add reference/ocaml/run.py compiler/m2/development/stream_reference.py               # nothing
Commit '06'                                                 # 06 and a tree of your own
git show --stat --format= HEAD | Select-Object -Last 1      # 15 files changed, ...
git status --porcelain                                      # nothing
```

## 8. Test the shelf with the new evaluator

By their own words these programs were used on Linux only, so this is their first run on Windows.

```powershell
py -3 -B contrib\second-set\run.py -- $E | Select-Object -Last 1                         # PASS: 140 of 140 runs match, 140 in the set
(py -3 -B examples\run.py all --evaluator $E | Select-String '\| MATCH$' -CaseSensitive).Count      # a NOTE that this wasn't tried on Windows, then 28
Push-Location contrib\second-set; py -3 -B test_runner.py; $LASTEXITCODE; Pop-Location   # Ran 15 tests, OK, 0
git status --porcelain                                      # nothing
```

The run slot is free now. Keep the build slot: Lean builds in step 9.

## 9. The proofs: commits 07 to 12

```powershell
foreach ($k in '07', '08', '09', '10', '11') { Put $k; Commit $k }      # five lines, 07 to 11, each with a tree of your own
```

**Only if the owner wants the sentence on the front page:**

```powershell
Put '12'; Commit '12'                                       # 12 and a tree of your own
```

Then Lean, with one thread.

```powershell
Set-Location "$W\repo\reference\lean\E3"
py -3 -B checks\quotes.py; $LASTEXITCODE                    # ... 0 faults, then 0
py -3 -B checks\pins.py; $LASTEXITCODE                      # pins: ... are the pinned ones, then 0
py -3 -B checks\build.py; $LASTEXITCODE                     # among others: build: passed; axioms: 1374 theorems; kernel again: 34 files passed; at last 0
py -3 -B checks\compare.py; $LASTEXITCODE                   # ... 132 documents, 360 events, 0 with a difference ..., then 0
```

```powershell
Set-Location "$W\repo\reference\lean\E3-shelf"
py -3 -B checks\check.py; $LASTEXITCODE                     # among others: build: passed; two lines "is that of the theorems"; kernel again: 46 files passed; at last 0
py -3 -B checks\check.py --faults | Select-Object -Last 1   # 8 of 8 faults noticed
Set-Location "$W\repo"
git status --porcelain                                      # nothing
```

The build slot is free now.

## 10. The last look before all is public

```powershell
(git log --format=%h $New).Count                            # 12, or 11 without commit 12
git log --format='%an | %ae | %cn | %ce' $New | Sort-Object -Unique      # ONE line: your name and address from step 4, twice
$Known = git log $Base --format='%ae%n%ce'
git log --format='%ae%n%ce' $New | Where-Object { $Known -cnotcontains $_ }              # nothing
git log -p $New | Select-String '[\w.+-]+@[\w-]+\.[\w.-]+' -AllMatches | ForEach-Object { $_.Matches } | ForEach-Object { $_.Value } | Sort-Object -Unique      # two lines: your address, and noreply@anthropic.com
@(git log --format='%G?' $New | Where-Object { $_ -ne 'N' }).Count                       # 0: no commit is signed
git rev-parse HEAD:examples HEAD:reference/lean HEAD:contrib HEAD:docs                   # the four names below
py -3 -B compiler\check_pins.py | Out-Null; $LASTEXITCODE   # 0
git status --porcelain                                      # nothing
```

```text
8708432b4ec2b7321b4b4baf079958b91bcd61f2
dac16cb658e2a8758c109e952621647c2cd61ba0
f8965e678dbe3fbb84527ef7450b0cf070895f8c
c0b730af313c7a0e4af56622fdd3f306f708e6e3
```

**If any other address is there, don't push.** Nothing is lost: see [When a step fails](#when-a-step-fails).

## 11. Push

Only with the yes that a push to the public repository needs in your team.

```powershell
git push origin HEAD:main                                   # the last line ends with HEAD -> main
git fetch -q origin main                                    # nothing
git diff --stat origin/main HEAD                            # nothing
```

Then in the team's own repository, on `main`, where `git status --porcelain` prints nothing:

```powershell
git pull --ff-only origin main                              # Fast-forward, and the files
```

Keep `$W\2-regular` and `$W\2-probe`: they are the images that `run.py` names from now on.

## When a step fails

Nothing is public before step 11. So if you are in doubt: stop, give the slots back, keep the window's text, and leave the folder `$W` as it is. **Never push a part.**

| What you see | Do this |
|---|---|
| **Step 3: another commit than `875e89ad`** | `main` has moved. Paste block A below. If it prints a file, stop: the packages have to be tried on the new `main`. If it prints nothing, write the new commit into the line `$Base = ...` of step 1, paste that block again, and go on. The names of trees on this page are then other ones; all other answers stay |
| **Step 3: a wrong digest, or `BAD`** | Stop. Those aren't the files that were tested |
| **`STOP at ...`** | `git reset -q --hard` takes away what isn't committed. `git log --oneline -12` shows which commits are there. Paste the line again without the numbers that are there. In step 6 paste only `Put '06'`. If it stops again, stop |
| **`Author identity unknown`, `no email was given`** | Do step 4. Then as for `STOP at ...` |
| **Another tree in step 5, or in `git write-tree`** | Begin again with a new folder: write `three-2` for `three-1` in the block of step 1. If it happens again, stop |
| **`check_pins.py` gives 1 or 2** | Block B below names the file. In steps 5 and 10: stop. In step 6: do the row for a second build |
| **Step 6: a first build says something else than "differs"** | The toolchain or a source isn't the pinned one. Stop |
| **Step 6: `pin.py` says `STOP`, or a second build ends with 1** | Once: block C below, then go on in step 6 at "Now the first pair". If the second pair differs again, this PC doesn't build the same image twice: stop |
| **Step 7, 8 or 9: a test fails** | Paste its line once more, without what stands behind the first `\|`, so that you see everything. If it fails again, stop |
| **Step 9: `lake` finds no toolchain** | `elan toolchain install leanprover/lean4:v4.34.0`, then the line again |
| **Step 10: a wrong name or address, or a signed commit** | Do step 4 again. Then block D below, which prints twelve lines `Executing: ...`, and step 10 from its top. The trees stay the same |
| **Step 11: `rejected`** | Somebody pushed meanwhile. Never force. Block E below. If it prints a file, stop. If it prints nothing: block F, then steps 10 and 11. The four names of step 10 may then be other ones |

A:

```text
git diff --name-only $Base HEAD -- README.md compiler/check_pins.py compiler/m2/development compiler/m2/editions contrib docs/start docs/spec examples reference
```

B:

```text
py -3 -B compiler\check_pins.py | Select-String 'different|unresolved|status'
```

C:

```text
git restore reference/ocaml/run.py compiler/m2/development/stream_reference.py
Remove-Item -Recurse -Force "$W\1-regular", "$W\1-probe", "$W\2-regular", "$W\2-probe" -ErrorAction SilentlyContinue
```

D:

```text
git rebase -q --exec 'git commit -q --amend --no-edit --no-gpg-sign --reset-author' $Base
```

E:

```text
git fetch -q origin main
$Theirs = git diff --name-only $Base origin/main
git diff --name-only $Base HEAD | Where-Object { $Theirs -ccontains $_ }
```

F:

```text
git rebase -q origin/main
$Base = git rev-parse origin/main; $New = "$Base..HEAD"
```

## Back

**Before step 11:** `Set-Location C:\; Remove-Item -Recurse -Force $W`

**After it**, in a clone where step 4 was done. New commits take the old ones back; the history stays. `git log --oneline 875e89adacfd5bb1d9f25c46ac66f5e5d81348d2..HEAD` shows the names of the commits; put them in for C01 to C12.

| Take back | Command |
|---|---|
| the sentence on the front page | `git revert --no-edit C12` |
| the proofs, with that sentence | `git revert --no-edit C07~1..C12` |
| the evaluator | `git revert --no-edit C06`. The old images fit again |
| the shelf | `git revert --no-edit C01~1..C05` |

SOURCE: each row was tried alone, and all from the last to the first give the tree of `875e89ad`. Then `check_pins.py` as in step 10 (0), `$New = 'origin/main..HEAD'`, the lines of step 10 that look at names, addresses and signatures, and the push of step 11.

## Time

Measured on Linux with four cores while other work ran; the PC is INFERENCE, a guess with room to spare. Reading and typing are in it.

| Steps | Here | On a PC | What it is |
|---|---:|---:|---|
| 1 to 5 | under 10 s | 5 min | typing |
| 6 | 40 s | 5 to 10 min | five images, the source gate |
| 7 and 8 | 1 min | 5 min | tests, no build |
| 9 | 5 to 7 min | 7 to 12 min | Lean: two builds, eight planted faults |
| 10 and 11 | under 10 s | 5 min | reading |

**Built twice:** the regular image and the probe image of the evaluator. Lean builds each folder once.

**At the same time**, without two builds at once: only the Lean checks of step 9 (build slot) beside steps 7 and 8 (run slot). Never two builds of step 6 together, and never Lean beside step 6. It saves some five minutes and costs a second window, so **if you are tired, don't**. If you want it: when step 6 is done, open a second window, paste the block of step 1, then

```text
git clone -q "$W\repo" "$W\lean"
Set-Location "$W\lean"
foreach ($k in '07', '08', '09', '10', '11') { Put $k }
```

and there the Lean blocks of step 9 with `$W\lean` in place of `$W\repo`. Commit nothing there. The first window goes on with steps 7 and 8, and in step 9 makes only the commits. SOURCE: `reference/lean` and `examples` are byte for byte the same with and without commit 06, and Lean's checks read no page that it changes.
