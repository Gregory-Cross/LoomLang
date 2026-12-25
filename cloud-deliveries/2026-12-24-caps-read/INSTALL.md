# Install on a Windows PC with about 6 GB free

PROPOSED. For **Windows PowerShell 5.1. On Windows all of it is NOT RUN;** the same steps ran on Linux with git and Python directly.

These five patches go on top of the tree of [the list's page for the PC](https://github.com/Gregory-Cross/LoomLang/blob/6d82b0a6bcbd28f031b6f5188b3594abf83b6650/cloud-deliveries/2026-12-24-list-read/INSTALL-PC.md), after its section 2 and before its section 3. Do both in one go: the proofs then have to be built only once.

- One window, the blocks in order. Behind `#` stands what must be seen. **Anything else: stop.**
- Hold the build slot, the run slot and the memory cap as AGENTS.md says. One Lean at a time.

## 1. Fetch

In the same window, after section 2 of that page; it has set `$REPO`, `$WORK` and `Py`.

```powershell
Set-Location "$WORK/after"
git rev-parse "HEAD^{tree}"                                           # 919304a504a167a2909d2df6d7c440420944429a
git -C $REPO fetch -q origin claude/cloud-2026-12-24-caps-read; $LASTEXITCODE        # 0
git -C $REPO archive --format=zip -o "$WORK/c.zip" FETCH_HEAD cloud-deliveries/2026-12-24-caps-read; $LASTEXITCODE      # 0
Expand-Archive "$WORK/c.zip" "$WORK/c"
$K = "$WORK/c/cloud-deliveries/2026-12-24-caps-read"
```

## 2. Put them in

```powershell
foreach ($N in '41-cap-23', '42-cap-10', '43-cap-25', '44-print-the-cap', '45-words') {
  git apply --index "$K/patches/$N.patch"; if ($LASTEXITCODE) { "STOP at $N"; break }
  git commit -q -F "$K/patches/$N.msg"; if ($LASTEXITCODE) { "STOP at $N"; break }; "in: $N" }      # five times "in:"
git status --porcelain                                                # nothing
git rev-parse "HEAD^{tree}"                                           # @TREE
```

41 has to come first, since 42 and 43 use its three files in `Shelf4/Cap`. 44 needs 41 to 43, and 45 needs 44. To stop after 43 is possible; so is leaving out all five.

## 3. Quick tests, a minute

```powershell
Py examples/run_test.py; $LASTEXITCODE                                # "0 wrong", 0
Py examples/run.py 23-refutation --cap; $LASTEXITCODE                 # "at most 170859 work and 18448 construction, ...", three lines, 0
```

Then section 3 of the other page as it stands: still 64 `MATCH`.

## 4. The proofs

Section 4 of the other page, with other numbers in its last line. The new files need @MEM GB at most, less than the 2.7 and 3.9 GB that the page names.

```powershell
"{0:N1} GB free" -f ((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory / 1MB)      # 4.5 or more, else close something first
$env:LEAN_NUM_THREADS = '1'
Set-Location "$WORK/after/reference/lean/E4-shelf"
lake build Shelf4 LoomE4.Decode Shelf.Pell.ShelfAudit Shelf4.Network.Pins Shelf; $LASTEXITCODE      # 0
Py checks/check.py; $LASTEXITCODE                                     # "fingerprints: 175 theorems, 0 moved", "313 files passed", 13726 proofs, 0; needs @CHK GB
```

The check judges the whole folder, so it has to run only once, after all patches. With the five patches it reads 37 files and 1357 proofs more than without.

## Back

Before the merge there is nothing to undo. To take out only these five: `git reset --keep HEAD~5`, if nothing stands on top and nothing was pushed; after a push `git revert --no-edit HEAD~5..HEAD`.

In section 6 and in "Back" of the other page the tree is then the one above, in place of `919304a5…`.
