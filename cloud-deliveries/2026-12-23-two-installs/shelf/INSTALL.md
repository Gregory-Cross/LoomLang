# Install the shelf and the pages

**For Windows PowerShell 5.1.** What stands after `#` is the expected answer. **If you see something else, stop.** Everything happens in a clone of its own. Your repository is touched only in the last part. Until then you can delete `$W` and begin again.

**Don't add `2>&1` to a command.** PowerShell 5.1 then shows each line that a program writes to standard error as a red `NativeCommandError`, also when all is well. The PowerShell ISE does so even without it: use the console. The number after a command, `$LASTEXITCODE`, counts, not the colour.

SOURCE: every line was run from this page on Linux, in PowerShell 7 with the argument passing of 5.1. **On Windows and in 5.1 itself: NOT RUN.**

## 1. Prepare

In the root of your repository, on `main`. Keep one window for the whole page: a new one doesn't know `$W`, `$R` and `$P`.

```powershell
$W = 'C:\LoomBuild\shelf-1'; $R = (Get-Location).Path
$env:PYTHONUTF8 = '1'; $env:PYTHONDONTWRITEBYTECODE = '1'
Test-Path $W                                      # False
py -3 -c "import sys; print(sys.version_info >= (3, 10))"     # True
git status --porcelain                            # nothing
git branch --show-current                         # main
git merge-base --is-ancestor 875e89adacfd5bb1d9f25c46ac66f5e5d81348d2 HEAD; $LASTEXITCODE     # 0
```

```powershell
New-Item -ItemType Directory $W | Out-Null        # nothing
git fetch -q origin claude/cloud-2026-12-23-two-installs     # nothing
git archive --format=zip -o "$W\d.zip" FETCH_HEAD cloud-deliveries/2026-12-23-two-installs/shelf     # nothing
Expand-Archive "$W\d.zip" "$W\d"                  # nothing
$P = "$W\d\cloud-deliveries\2026-12-23-two-installs\shelf"
(Get-FileHash "$P\SHA256SUMS").Hash               # 00F1CC1C7B7C4CA64131E638654C55D728D79C111641D4CFA65FBE74A27AFF6B
Get-Content "$P\SHA256SUMS" | ForEach-Object { $h, $n = $_ -split '  ', 2; if ((Get-FileHash "$P\$n").Hash -eq $h) { 'OK' } else { "BAD $n" } } | Group-Object | ForEach-Object { "$($_.Count) $($_.Name)" }     # 10 OK
git clone -q --no-hardlinks --branch main $R "$W\repo"     # nothing
Set-Location "$W\repo"
git config user.name (git log -1 --format=%an)    # nothing
git config user.email (git log -1 --format=%ae)   # nothing
git config user.email                             # claude-a@loom.invalid
```

**Look at the last answer.** A clone doesn't take over the name and address of your repository. Without these two lines Git would put in those of the whole computer, perhaps a private address, and every commit on `main` becomes public.

## 2. Five commits in the clone

```powershell
foreach ($n in '1-loop-page', '2-second-set', '3-table', '4-front-pages', '5-limits') { git apply --index "$P\$n.patch"; if ($LASTEXITCODE) { "STOP $n"; break }; git commit -q -F "$P\$n.msg"; "$n $LASTEXITCODE" }     # five lines, each ends with 0
git rev-parse 'HEAD^{tree}'                       # on 875e89ad: 2c639294782fe4636b3af1c8cd4d8f9e542b436e. On a later commit: another name
git diff --stat HEAD~5 HEAD -- compiler reference playground      # nothing
git log -5 --format=%ae | Sort-Object -Unique     # claude-a@loom.invalid
git status --porcelain                            # nothing
```

Patches 1 to 3 are the bytes of the delivery of 2026-12-23. Patches 4 and 5 are new.

## 3. Test

`$E` is the reference evaluator, the regular image that `reference/ocaml/run.py` names. Hold the run slot.

```powershell
$E = 'C:\PATH\evaluator.exe'
Test-Path $E                                      # True
py -3 -B contrib\second-set\run.py -- $E | Select-Object -Last 1        # PASS: 140 of 140 runs match, 140 in the set
py -3 -B examples\run.py 14-changing-table --evaluator $E                # two lines, each ends with MATCH. Above them a NOTE about memory
(py -3 -B examples\run.py all --evaluator $E | Select-String '\| MATCH$' -CaseSensitive).Count      # 28
Push-Location contrib\second-set; py -3 -B test_runner.py; $LASTEXITCODE; Pop-Location             # Ran 15 tests, OK, 0
git status --porcelain                            # nothing
```

`docs/start/check_pages.py` runs on Linux only. There it said `96 as printed, 0 not`.

## 4. Bring it into the repository

Whoever commits in the team does this.

```powershell
Set-Location $R
git status --porcelain                            # nothing
git fetch -q "$W\repo" main                       # nothing
git merge --ff-only FETCH_HEAD                    # Updating ..., Fast-forward, the files
git status --porcelain                            # nothing
```

`git merge --ff-only` makes no new commit and never writes over a file that somebody changed. If it stops, nothing was lost:

| It says | Then |
|---|---|
| `Not possible to fast-forward`: `main` has moved | If the new commits touch none of our files: `Set-Location "$W\repo"; git pull -q --rebase origin main`, then this part again from the top. Else begin again with a new `$W` |
| `would be overwritten` | Somebody has work in one of our files. Ask whose it is. Don't move it away yourself |
| `unable to unlink`, `Permission denied` | A program holds a file open. Some files may be new already, `main` hasn't moved. Close the program. `git reset -q FETCH_HEAD` changes no file. `git status --porcelain` then names the files that were held: `git restore` with just these names |

## Back

- **Before part 4:** `Set-Location $R; Remove-Item -Recurse -Force $W`
- **After it:** `git revert --no-edit A~5..A` with the name of the fifth commit for A.
