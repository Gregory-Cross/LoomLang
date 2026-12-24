# Installing the faster evaluator

PROPOSED. **For Windows PowerShell 5.1.** Six patches, one commit. No script here touches Git: you type each command and see its answer.

**Everything happens in a clone of its own.** Your repository is touched by one command, the last but two, and that one only moves `main` forward. So until then nothing of anybody can be lost, whatever breaks off: delete the folder `$W` and begin again.

SOURCE: every block was run from this page on Linux, in PowerShell 7 set to pass arguments as 5.1 does. There `run.py build`, `run.py run` and `check_pins.py`, which need the PC, had stand-ins; the source gate ran with OCaml 5.5.2 for Linux ([log](../logs/pages.txt)). **On Windows: NOT RUN.**

**If you see something other than what stands here, stop.** Hold the build slot and the run slot for parts 2 and 3, as always.

## 1. Prepare

In the root of your repository, on `main`:

```powershell
$W = 'C:\LoomBuild\evaluator-b'; $K = 'main'            # with edition 4 already installed (its step 10 too): $K = 'four'
$R = (Get-Location).Path; $env:PYTHONDONTWRITEBYTECODE = '1'; $env:PYTHONUTF8 = '1'
Test-Path $W                                            # False
Test-Path "$env:LOOM_OCAML_TOOLCHAIN\ocaml\bin"         # True
git status --porcelain                                  # nothing
git branch --show-current                               # main
```

```powershell
New-Item -ItemType Directory $W | Out-Null              # nothing
git fetch -q origin claude/cloud-2026-12-23-lean-and-evaluator     # nothing
git archive --format=zip -o "$W\d.zip" FETCH_HEAD cloud-deliveries/2026-12-23-lean-and-evaluator/b     # nothing
Expand-Archive "$W\d.zip" "$W\d"                        # nothing
$P = "$W\d\cloud-deliveries\2026-12-23-lean-and-evaluator\b"
Get-Content "$P\SHA256SUMS" | ForEach-Object { $h, $n = $_ -split '  ', 2; if ((Get-FileHash "$P\$n").Hash -eq $h) { 'OK' } else { "BAD $n" } } | Group-Object | ForEach-Object { "$($_.Count) $($_.Name)" }     # 14 OK
git clone -q --no-hardlinks --branch main $R "$W\repo"  # nothing
Set-Location "$W\repo"
git diff --stat 4f07c55f64c65d85cfdf6802b48e21183f93eb77 HEAD -- reference/ocaml docs/start/MESSAGES.md compiler/m2/development/stream_reference.py     # nothing. With $K = 'four': the changes of edition 4
```

From here on you are in the clone.

## 2. Build

The image of today first, for the source gate. Afterwards this can't be made any more.

```powershell
py -3 -B reference/ocaml/run.py build --toolchain $env:LOOM_OCAML_TOOLCHAIN --out "$W\0-probe" --probe; $LASTEXITCODE     # a path, then 0
foreach ($n in '1-ledger', '2-text', '3-sites', '4-words', '5-tree', '6-kept') { git apply --index "$P\patches\$K\$n.patch"; "$n $LASTEXITCODE" }     # six lines, each ends with 0
git write-tree                                          # on 4f07c55f: ae72aaaeefc427600a8125770746f8e13d701883
py -3 -B reference/ocaml/run.py build --toolchain $env:LOOM_OCAML_TOOLCHAIN --out "$W\1-regular"; $LASTEXITCODE           # "built evaluator differs from the regular reference", then 1. Right this once: the new image has no pin yet
py -3 -B reference/ocaml/run.py build --toolchain $env:LOOM_OCAML_TOOLCHAIN --out "$W\1-probe" --probe; $LASTEXITCODE     # the same with "probe", then 1
py -3 -B "$P\pin.py" "$W\1-regular" "$W\1-probe"        # regular, probe, run.py, written
py -3 -B reference/ocaml/run.py build --toolchain $env:LOOM_OCAML_TOOLCHAIN --out "$W\2-regular"; $LASTEXITCODE           # a path, then 0
py -3 -B reference/ocaml/run.py build --toolchain $env:LOOM_OCAML_TOOLCHAIN --out "$W\2-probe" --probe; $LASTEXITCODE     # a path, then 0
git add reference/ocaml/run.py compiler/m2/development/stream_reference.py      # nothing
```

`pin.py` writes three values into two files of the clone, and nothing if the builds aren't those of just these sources.

## 3. Test

```powershell
$E = "$W\2-regular\evaluator.exe"; $B = "$W\2-probe\evaluator.exe"; $T = 'compiler/m2/editions/E3/tests/run.py'
$HE = (Get-FileHash $E).Hash.ToLower(); $HB = (Get-FileHash $B).Hash.ToLower()
py -3 -I -B reference/ocaml/tests/kept.py $E | Select-Object -Last 1        # PASS
py -3 -I -B $T evaluator $E $HE | Select-Object -Last 1                     # PASS
py -3 -I -B $T evaluator $E $HE renamed | Select-Object -Last 1             # PASS, renamed
py -3 -I -B $T evaluator $B $HB --probe | Select-Object -Last 1             # PASS, probe
py -3 -I -B $T evaluator $B $HB --probe renamed | Select-Object -Last 1     # PASS, probe, renamed
py -3 -I -B $T evaluator $E $HE --own-words | Where-Object { $_ -match 'OTHER WORDS' }   # one line: 4 refusals of 2 documents. Both are about more than 100,000 faults
```

```powershell
$suites = (py -3 -B -c "import sys; sys.path.insert(0, 'reference/ocaml'); import run; print(*run.SUITES)") -split ' '; $suites.Count     # 13
foreach ($kind in 'regular', 'probe') { foreach ($one in $suites) { py -3 -B reference/ocaml/run.py run --build "$W\2-$kind" --out "$W\s-$kind-$one" --suite $one | Out-Null; if ($LASTEXITCODE) { "FAILED $kind $one" } } }     # nothing, after some minutes
(Get-ChildItem -Directory "$W\s-*").Count                # 26
py -3 -B compiler/check_pins.py | Out-Null; $LASTEXITCODE                   # 0
py -3 -B reference/ocaml/tools/source-gate/source_gate.py --sources "$W\2-probe" --base "$W\0-probe" --ocaml-root $env:LOOM_OCAML_TOOLCHAIN | Set-Content "$W\gate.json"; $LASTEXITCODE     # 0
py -3 -c "import json, sys; d = json.load(open(sys.argv[1])); print(d['in_scope_count'], d['open_item_count'])" "$W\gate.json"     # 0 2971: no open guard, and the rows for the owner. With $K = 'four': 0 3002
```

Only with `$K = 'four'`:

```powershell
foreach ($a in @($E), @($E, '--renamed'), @($B)) { $x = $a[0].Replace('\', '/'); py -3 -B compiler/m2/editions/E4/tests/run.py --set large $a[1..9] --cmd "$x {key} {observer} program-stdin {bytes}" | Select-Object -Last 1 }     # three lines, each ends with: Every run is a match
```

A machine under heavy load can say `incomplete` here for a document that takes long. Then run it again with nothing beside it.

## 4. Commit in the clone

```powershell
git diff --stat                                         # nothing: the tests changed no file
git commit -q -F "$P\message.txt"                       # nothing
git status --porcelain                                  # nothing
git show --stat --format=%s HEAD | Select-Object -Last 1        # 14 files changed. With $K = 'four' the same
```

## 5. Bring it into the repository

Whoever commits in the team does this. If the team wants its manifest over the changed files instead, `git diff --binary HEAD~1 HEAD` in the clone is the whole change.

```powershell
Set-Location $R
git status --porcelain                                  # nothing
git fetch -q "$W\repo" main                             # nothing
git merge --ff-only FETCH_HEAD                          # Updating ..., Fast-forward, the 14 files
git status --porcelain                                  # nothing
py -3 -B compiler/check_pins.py | Out-Null; $LASTEXITCODE       # 0
```

`git merge --ff-only` never makes a new commit and never writes over a file that somebody changed. If it stops, it says why:

| It says | What happened | Then |
|---|---|---|
| `Not possible to fast-forward` | `main` has moved. Nothing was changed | If the new commits touch none of our 14 files: `Set-Location "$W\repo"; git pull -q --rebase origin main`, then part 5 again from the top. Else begin again at part 1 with a new `$W` |
| `Your local changes ... would be overwritten`, or `untracked working tree files would be overwritten` | Somebody has work in one of our files. Nothing was changed | Ask whose it is. Don't move it away yourself |
| `unable to unlink` or `Permission denied` | **A program holds a file open** (an editor, a virus scanner). Some files are new already, `main` hasn't moved | Close the program. `git reset -q FETCH_HEAD` changes no file, it only says that `main` is there now. Then `git status --porcelain` names the files that were held. `git restore` with just these names, and it prints nothing |

## Back

- **Before part 5:** `Set-Location $R; Remove-Item -Recurse -Force $W`. The repository never knew.
- **After it:** `git revert --no-edit NAME` with the name of the commit. It takes back this commit alone, also if others came after it, and the old images fit again.
