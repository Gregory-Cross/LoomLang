# Install the two proofs (Windows PowerShell 5.1)

Six patches for `main` at `875e89adacfd5bb1d9f25c46ac66f5e5d81348d2`. They add the folder `reference/lean/E3-shelf` and change five existing files. The steps were tried on Linux with the same Git, Lean and Python commands; on Windows they are NOT RUN. Times are from Linux with one thread; a PC may differ. If an answer isn't the expected one, stop.

Open PowerShell in the folder of the clone. In every new window repeat step 3's first line.

**1. The clone is clean and at the right commit.**

```powershell
git status --short
git rev-parse HEAD
```

Expected: nothing from the first; `875e89adacfd5bb1d9f25c46ac66f5e5d81348d2` from the second. At a later commit steps 6 and 7 may still work, but the number in step 7 is then another one.

**2. Fetch the branch with the patches.**

```powershell
git fetch origin claude/cloud-2026-12-23-two-proved-programs
```

Expected: a line that ends in `-> FETCH_HEAD`.

**3. Unpack the patches outside the clone.** (Don't use `git show … > file`: PowerShell 5.1 would write it in another encoding.)

```powershell
$t = Join-Path $env:TEMP 'loom-two'
New-Item -ItemType Directory $t | Out-Null
git archive --format=zip -o "$t\p.zip" FETCH_HEAD:cloud-deliveries/2026-12-23-two-proved-programs/patches
Expand-Archive "$t\p.zip" "$t\p"
(Get-ChildItem "$t\p\*.patch").Count
```

Expected: `6`. If the folder exists already, choose another name in the first line.

**4. Their bytes are right.**

```powershell
Get-Content "$t\p\SHA256SUMS" | ForEach-Object { $h, $n = $_ -split '\s+'; "$n " + ((Get-FileHash "$t\p\$n").Hash -eq $h) }
```

Expected: six lines, each ending in `True`.

**5. They fit.**

```powershell
git apply --check --index (Get-ChildItem "$t\p\0001*.patch").FullName
```

Expected: nothing. (The later patches build on the first, so only this one can be tried alone.)

**6. Apply them, as six commits.**

```powershell
git am (Get-ChildItem "$t\p\*.patch" | Sort-Object Name).FullName
```

Expected: six lines that begin with `Applying:`, and no `error`. If one fails: `git am --abort` puts everything back.

**7. The result is the one that was checked.**

```powershell
git rev-parse "HEAD^{tree}"
git status --short
```

Expected: `8af35fff6c4001d44259869f622892b266c10303` and then nothing.

**8. The checks of E3 still pass.**

```powershell
Set-Location reference\lean\E3
$env:LEAN_NUM_THREADS = '1'
python -B checks\quotes.py
python -B checks\pins.py
python -B checks\build.py
python -B checks\compare.py
```

Expected: `build: passed`, `1374 theorems` (1367 before: seven are no longer private), `kernel again: 34 files passed`; compare: 132 documents, 360 events, 0 differences. About three minutes. If `python` is unknown, write `py`.

**9. The new folder's check passes.**

```powershell
Set-Location ..\E3-shelf
python -B checks\check.py
```

Expected: `build: passed`, two lines `is that of the theorems` (9 and 25 definitions), `audit: passed`, `kernel again: 46 files passed`. About two and a half minutes, about 1.6 GB of memory.

**10. Its planted faults are noticed.**

```powershell
python -B checks\check.py --faults
Set-Location ..\..\..
git status --short
```

Expected: `8 of 8 faults noticed` (two minutes on Linux), then nothing.

**11. Publish** only when all of this is so and the owner has said yes: `git push origin main`. Before the push, `git reset --keep 875e89adacfd5bb1d9f25c46ac66f5e5d81348d2` takes the six commits back.
