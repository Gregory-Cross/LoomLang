# Install, in Windows PowerShell 5.1

The patches fit commit `875e89adacfd5bb1d9f25c46ac66f5e5d81348d2`. They add three files to `docs/start` and change four there. Nothing under `compiler` or `reference` changes. Checked on Linux: they also apply after the six patches of `claude/cloud-2026-12-23-edition-four-whole`.

**1. Get the package**, byte for byte. (Don't write a patch with `git show ... > file`: PowerShell 5.1 changes its bytes.)

```powershell
cd <your clone>
git status --short
git rev-parse HEAD
git fetch origin claude/cloud-2026-12-23-run-sheet
git archive --format=zip -o C:\LoomBuild\run-sheet.zip FETCH_HEAD cloud-deliveries/2026-12-23-run-sheet
Expand-Archive C:\LoomBuild\run-sheet.zip C:\LoomBuild\run-sheet
$p = "C:\LoomBuild\run-sheet\cloud-deliveries\2026-12-23-run-sheet\patches"
```

Expected: no line from `git status`, then the commit above.

**2. Compare the fingerprints.** Every line must say `True`.

```powershell
Get-Content $p\SHA256SUMS | ForEach-Object { $h, $n = $_ -split '  '; "$n $((Get-FileHash "$p\$n").Hash -eq $h)" }
```

**3. Apply.** The second command only runs if the first is silent.

```powershell
git apply --check "$p\1-run-sheet.patch" "$p\2-pages.patch"
if ($LASTEXITCODE -eq 0) { git apply --index "$p\1-run-sheet.patch" "$p\2-pages.patch" }
git status --short
```

Expected:

```text
M  docs/start/CHECK-A-RECORD.md
M  docs/start/RECORD.md
A  docs/start/RUN-SHEET.md
M  docs/start/RUN.md
M  docs/start/check_pages.py
A  docs/start/run_sheet.py
A  docs/start/test_run_sheet.py
```

**4. Test.** Python 3.10 or later, about 20 seconds.

```powershell
py -3 docs\start\test_run_sheet.py
$LASTEXITCODE
```

Expected: `162 as expected, 0 not`, then `0`. Then the other nine checks of [WINDOWS.md](WINDOWS.md).

**5. On a Linux machine** with OCaml, before the commit: `python3 docs/start/check_pages.py`, about 20 seconds. Expected: `89 as printed, 0 not`.

**Back out:** `git apply --index -R "$p\1-run-sheet.patch" "$p\2-pages.patch"`

The two patches belong into one commit: patch 2 links to the page that patch 1 adds.
