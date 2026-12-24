# Install the faster evaluator

One commit of seven patches. Patches 1 to 6 and `pin.py` are the bytes of the delivery of 2026-12-23, patch 7 is new. It may go in before the shelf or after it.

**For Windows PowerShell 5.1.** What stands after `#` is the expected answer. **If you see something else, stop.** Everything happens in a clone of its own. Your repository is touched only in the last part. Until then you can delete `$W` and begin again.

**Don't add `2>&1` to a command.** PowerShell 5.1 then shows each line that a program writes to standard error as a red `NativeCommandError`, also when all is well. The PowerShell ISE does so even without it: use the console. The number after a command, `$LASTEXITCODE`, counts, not the colour.

SOURCE: every line was run from this page on Linux, in PowerShell 7 with the argument passing of 5.1. **On Windows and in 5.1 itself: NOT RUN.** `run.py build`, `run.py run` and `check_pins.py`, which need the PC, had stand-ins there.

## 1. Prepare

In the root of your repository, on `main`. Keep one window for the whole page: a new one doesn't know `$W`, `$R` and `$P`.

```powershell
$W = 'C:\LoomBuild\evaluator-c'; $R = (Get-Location).Path
$env:PYTHONUTF8 = '1'; $env:PYTHONDONTWRITEBYTECODE = '1'
Test-Path $W                                      # False
Test-Path "$env:LOOM_OCAML_TOOLCHAIN\ocaml\bin"   # True
py -3 -c "import sys; print(sys.version_info >= (3, 10))"     # True
git status --porcelain                            # nothing
git branch --show-current                         # main
git merge-base --is-ancestor 875e89adacfd5bb1d9f25c46ac66f5e5d81348d2 HEAD; $LASTEXITCODE     # 0
```

```powershell
New-Item -ItemType Directory $W | Out-Null        # nothing
git fetch -q origin claude/cloud-2026-12-23-two-installs     # nothing
git archive --format=zip -o "$W\d.zip" FETCH_HEAD cloud-deliveries/2026-12-23-two-installs/evaluator     # nothing
Expand-Archive "$W\d.zip" "$W\d"                  # nothing
$P = "$W\d\cloud-deliveries\2026-12-23-two-installs\evaluator"
(Get-FileHash "$P\SHA256SUMS").Hash               # 6C021A715C4130948629C1B1BF6E3176A51223AD82DB46F9F4113E67C66F282D
Get-Content "$P\SHA256SUMS" | ForEach-Object { $h, $n = $_ -split '  ', 2; if ((Get-FileHash "$P\$n").Hash -eq $h) { 'OK' } else { "BAD $n" } } | Group-Object | ForEach-Object { "$($_.Count) $($_.Name)" }     # 9 OK
git clone -q --no-hardlinks --branch main $R "$W\repo"     # nothing
Set-Location "$W\repo"
git config user.name (git log -1 --format=%an)    # nothing
git config user.email (git log -1 --format=%ae)   # nothing
git config user.email                             # claude-a@loom.invalid
```

**Look at the last answer.** A clone doesn't take over the name and address of your repository. Without these two lines Git would put in those of the whole computer, perhaps a private address, and every commit on `main` becomes public.

```powershell
git diff --stat 4f07c55f64c65d85cfdf6802b48e21183f93eb77 HEAD -- reference/ocaml docs/start/MESSAGES.md compiler/m2/development/stream_reference.py     # nothing
```

This compares everything that the evaluator is built from, and all 14 files of the commit, with the commit for which the patches were made. On `875e89ad` it prints nothing. If it prints a file, stop, also if the patches still apply: then edition 4 or another change of the evaluator is in, and this page isn't for it.

## 2. Build

Hold the build slot and the run slot for parts 2 and 3. The image of today comes first, for the source gate. Afterwards it can't be made any more.

```powershell
py -3 -B reference/ocaml/run.py build --toolchain $env:LOOM_OCAML_TOOLCHAIN --out "$W\0-probe" --probe; $LASTEXITCODE     # a path, then 0
foreach ($n in '1-ledger', '2-text', '3-sites', '4-words', '5-tree', '6-kept', '7-missing-site') { git apply --index "$P\$n.patch"; "$n $LASTEXITCODE" }     # seven lines, each ends with 0
git write-tree                                    # on 875e89ad: bd7f225706f16ed2b25038cfef0acb47db2afd71. With the shelf in front: 348e5c56c5039c70a287d362ada0f9ca6a04de65
py -3 -B reference/ocaml/run.py build --toolchain $env:LOOM_OCAML_TOOLCHAIN --out "$W\1-regular"; $LASTEXITCODE           # an error that ends "built evaluator differs from the regular reference. See ...", then 1. Right this once: the new image has no pin yet
py -3 -B reference/ocaml/run.py build --toolchain $env:LOOM_OCAML_TOOLCHAIN --out "$W\1-probe" --probe; $LASTEXITCODE     # the same with "probe", then 1
py -3 -B "$P\pin.py" "$W\1-regular" "$W\1-probe"  # regular, probe, run.py, written
git diff --stat | Select-Object -Last 1           # 2 files changed, 3 insertions(+), 3 deletions(-)
git --no-pager diff -U0                                 # see below
```

**What a person must see in the last answer.** Three lines were replaced, each by the same line with other numbers: `"regular": (` and `"probe": (` in `run.py`, `RUNNER_SHA256` in `stream_reference.py`. If `pin.py` stopped in the middle, `git restore reference/ocaml/run.py compiler/m2/development/stream_reference.py` brings back the state before it.

Now build again. **This is what checks the pins:** `run.py` compares the sources with its own list and the second images with the numbers just written. Then compare by eye.

```powershell
py -3 -B reference/ocaml/run.py build --toolchain $env:LOOM_OCAML_TOOLCHAIN --out "$W\2-regular"; $LASTEXITCODE           # a path, then 0
py -3 -B reference/ocaml/run.py build --toolchain $env:LOOM_OCAML_TOOLCHAIN --out "$W\2-probe" --probe; $LASTEXITCODE     # a path, then 0
foreach ($k in 'regular', 'probe') { $h = (Get-FileHash "$W\2-$k\evaluator.exe").Hash.ToLower(); $h; @(Select-String $h reference/ocaml/run.py -SimpleMatch).Count }     # a digest, 1, another digest, 1. The two digests are those that pin.py printed
(Get-FileHash reference/ocaml/run.py).Hash.ToLower()      # the one that pin.py printed for run.py
git add reference/ocaml/run.py compiler/m2/development/stream_reference.py      # nothing
```

## 3. Test

```powershell
$E = "$W\2-regular\evaluator.exe"; $B = "$W\2-probe\evaluator.exe"; $T = 'compiler/m2/editions/E3/tests/run.py'
$HE = (Get-FileHash $E).Hash.ToLower(); $HB = (Get-FileHash $B).Hash.ToLower()
py -3 -I -B reference/ocaml/tests/kept.py $E | Select-Object -Last 2        # 42 programs, ..., then PASS
py -3 -I -B $T evaluator $E $HE | Select-Object -Last 1                     # PASS
py -3 -I -B $T evaluator $E $HE renamed | Select-Object -Last 1             # PASS, renamed
py -3 -I -B $T evaluator $B $HB --probe | Select-Object -Last 1             # PASS, probe
py -3 -I -B $T evaluator $B $HB --probe renamed | Select-Object -Last 1     # PASS, probe, renamed
py -3 -I -B $T evaluator $E $HE --own-words | Where-Object { $_ -match 'OTHER WORDS' }     # one line: 4 refusals of 2 documents
```

```powershell
$suites = (py -3 -B -c "import sys; sys.path.insert(0, 'reference/ocaml'); import run; print(*run.SUITES)") -split ' '; $suites.Count     # 13
foreach ($kind in 'regular', 'probe') { foreach ($one in $suites) { py -3 -B reference/ocaml/run.py run --build "$W\2-$kind" --out "$W\s-$kind-$one" --suite $one | Out-Null; if ($LASTEXITCODE) { "FAILED $kind $one" } } }     # nothing, after some minutes
(Get-ChildItem -Directory "$W\s-*").Count         # 26
py -3 -B compiler/check_pins.py | Select-Object -Last 1; $LASTEXITCODE      # a line without INCOMPLETE, then 0
py -3 -B reference/ocaml/tools/source-gate/source_gate.py --sources "$W\2-probe" --base "$W\0-probe" --ocaml-root $env:LOOM_OCAML_TOOLCHAIN | Set-Content "$W\gate.json"; $LASTEXITCODE     # 0
py -3 -c "import json, sys; d = json.load(open(sys.argv[1])); print(d['in_scope_count'], d['open_item_count'])" "$W\gate.json"     # 0 2971: no open guard, and the rows for the owner
```

## 4. Commit in the clone

```powershell
git diff --stat                                   # nothing: the tests changed no file
git commit -q -F "$P\message.txt"                 # nothing
git status --porcelain                            # nothing
git show --stat --format=%ae HEAD | Select-Object -First 1 -Last 1          # claude-a@loom.invalid, then 14 files changed
```

## 5. Bring it into the repository

Whoever commits in the team does this. If the team wants its manifest over the changed files instead: `git diff --binary --output="$W\all.patch" HEAD~1 HEAD` in the clone. Not with `>`, which in 5.1 writes UTF-16 and makes a patch that Git can't read.

```powershell
Set-Location $R
git status --porcelain                            # nothing
git fetch -q "$W\repo" main                       # nothing
git merge --ff-only FETCH_HEAD                    # Updating ..., Fast-forward, the files
git status --porcelain                            # nothing
py -3 -B compiler/check_pins.py | Out-Null; $LASTEXITCODE       # 0
```

`git merge --ff-only` makes no new commit and never writes over a file that somebody changed. If it stops, nothing was lost:

| It says | Then |
|---|---|
| `Not possible to fast-forward`: `main` has moved | If the new commits touch none of our files: `Set-Location "$W\repo"; git pull -q --rebase origin main`, then this part again from the top. Else begin again with a new `$W` |
| `would be overwritten` | Somebody has work in one of our files. Ask whose it is. Don't move it away yourself |
| `unable to unlink`, `Permission denied` | A program holds a file open. Some files may be new already, `main` hasn't moved. Close the program. `git reset -q FETCH_HEAD` changes no file. `git status --porcelain` then names the files that were held: `git restore` with just these names |

## Back

- **Before part 5:** `Set-Location $R; Remove-Item -Recurse -Force $W`
- **After it:** `git revert --no-edit NAME` with the name of the commit. The old images fit again.
