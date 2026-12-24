# Installing the Lean text of edition 4

PROPOSED. **For Windows PowerShell 5.1.** One patch, `E4.patch`. It adds 73 files under `reference/lean/E4` and changes none. It takes the place of `E4.patch` of `claude/cloud-2026-12-23-lean-four-final`; `nits.patch` is the difference, for reading only.

**When:** after the nine patches of edition 4 (`claude/cloud-2026-12-23-edition-four` at `1e2c98c`). Before or after the faster evaluator: they share no file. **Not before the price of the long division is settled;** if it changes, follow `../PRICE.md` first.

**Needed:** Python 3.9 or later, `elan`, 2.5 GB of free memory.

SOURCE: every command of parts 2 and 3 was run on Linux, with the answers that stand here. The delivery before this one ran the build and `e4run` with Lean for Windows under Wine. **On Windows itself: NOT RUN.** If you see something other than what stands here, stop.

## 1. Apply

In the root of the repository:

```powershell
$P = 'C:\LoomBuild\lean-four'; $D = 'cloud-deliveries/2026-12-23-lean-and-evaluator/a'
git status --porcelain                                  # nothing
New-Item -ItemType Directory $P | Out-Null              # nothing
git fetch -q origin claude/cloud-2026-12-23-lean-and-evaluator      # nothing
git archive --format=zip -o "$P\d.zip" FETCH_HEAD $D    # nothing
Expand-Archive "$P\d.zip" "$P\d"                        # nothing
(Get-FileHash "$P\d\$D\E4.patch").Hash.ToLower()        # ea2df623e0c403b1eb465225204f1161f5015d24cbf26e916af9271a49d22341
git apply --index "$P\d\$D\E4.patch"; $LASTEXITCODE     # 0
Get-Content "$P\d\$D\SHA256SUMS" | ForEach-Object { $h, $n = $_ -split '  ', 2; if ((Get-FileHash $n).Hash -eq $h) { 'OK' } else { "BAD $n" } } | Group-Object | ForEach-Object { "$($_.Count) $($_.Name)" }     # 73 OK
```

## 2. The paths of Windows first

It builds two small files and takes about a minute, more if `elan` has to fetch Lean 4.34.0.

```powershell
Set-Location reference\lean\E4
lake build LoomE4.Value; $LASTEXITCODE                  # ... Build completed successfully (4 jobs). Then 0
```

| It says | Then |
|---|---|
| `... unexpected token '\'`, or `did not evaluate to true` in `Borrow.lean` | the paths are read wrongly. Stop; report this line and the output of `Get-Location` |
| `... stands in no folder above ...` | `reference\lean\E3` isn't beside `reference\lean\E4` |

The sign ✔ can look odd in the console. That does no harm.

## 3. The nine checks

```powershell
$env:PYTHONUTF8 = '1'
py -3 -B checks/quotes.py; $LASTEXITCODE                # quotations: 43 found in 4 pages, 0 faults. 0
py -3 -B checks/pins.py; $LASTEXITCODE                  # pins: the 4 files of edition 4 are the pinned ones, ... 0
py -3 -B checks/build.py; $LASTEXITCODE                 # some minutes. build: passed, audit: passed, kernel again: 44 files passed. 0
py -3 -B checks/compare.py; $LASTEXITCODE               # 132 documents, 360 events, 0 with a difference, ... 0
py -3 -B checks/later.py; $LASTEXITCODE                 # 305 documents, 0 differences, ... 52 of 52. 0
py -3 -B checks/edition3.py; $LASTEXITCODE              # ... 43 of them read here, all of these the pinned ones, ... 0
lake env lean checks/Statements.lean; $LASTEXITCODE     # ... statements: 674, the pinned ones. 0
lake build '@loomE3/LoomE3'; $LASTEXITCODE              # Build completed successfully (36 jobs). 0
lake env lean checks/Beside.lean; $LASTEXITCODE         # theorems of edition 3: 506. Here with the same statement: 484. ... 0
py -3 -B checks/testset.py; $LASTEXITCODE               # test set: 552 documents, and only "same". 0
Set-Location ..\..\..
```

The quotation marks around `'@loomE3/LoomE3'` are needed: without them PowerShell takes the `@` for its own sign. If PELL.patch is in, checks 6 and 8 name what it brought, and pass.

`py -3 -B checks/faults.py` plants the 48 faults of the folder. It needs no repeating here.

## 4. Commit

```powershell
git status --porcelain | Where-Object { $_ -notmatch '^A  reference/lean/E4/' }     # nothing
git commit -q -F "$P\d\$D\COMMIT.txt"                   # nothing
git status --porcelain                                  # nothing
```

**Back.** Before the commit `git apply --index -R "$P\d\$D\E4.patch"`: it takes back these 73 files alone, and refuses if somebody has changed one. After the commit `git revert --no-edit NAME`.
