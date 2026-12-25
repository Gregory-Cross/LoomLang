# Install on a Windows PC with about 6 GB free

PROPOSED. For **Windows PowerShell 5.1. On Windows all of it is NOT RUN;** the same steps ran on Linux with git and Python directly.

Fitted to main `e4a12b5d42c3ba3f624e17a7b81fc308b78a1b55`, which already holds patches 33 to 40.

- One window, the blocks in order. Behind `#` stands what must be seen. **Anything else: stop.**
- Hold the build slot, the run slot and the memory cap as AGENTS.md says. One Lean at a time. **For block 4 the cap must be 6 GB**, not its usual 1 GB.

## 1. Fetch, onto a new clone

The repository isn't touched before block 5.

```powershell
$env:PYTHONUTF8 = '1'
$REPO = (Get-Location).Path                                           # stand in the root of the repository, on main
$WORK = 'C:\LoomBuild\caps'                                           # a new folder, without spaces
New-Item -ItemType Directory $WORK | Out-Null
git status --porcelain                                                # nothing
$BASE = git rev-parse HEAD; git rev-parse "HEAD^{tree}"               # ab9e6a58b43345e5b8d8b6aaa25456ede033fe80
git fetch -q origin claude/cloud-2026-12-24-caps-read; $LASTEXITCODE  # 0
git archive --format=zip -o "$WORK\c.zip" FETCH_HEAD cloud-deliveries/2026-12-24-caps-read; $LASTEXITCODE      # 0
Expand-Archive "$WORK\c.zip" "$WORK\c"
$K = "$WORK\c\cloud-deliveries\2026-12-24-caps-read"
git clone -q -c core.autocrlf=false $REPO "$WORK\after"; $LASTEXITCODE       # 0
Set-Location "$WORK\after"
git checkout -q -B caps $BASE; $LASTEXITCODE                          # 0
git config user.name (git -C $REPO config user.name); git config user.email (git -C $REPO config user.email)
```

**A push publishes the name and the address in the commits.** `git log -1 --format=fuller` shows them after block 2.

If main has moved on and the first tree is another one: go on, but the tree at the end of block 2 is then another one too, and if `git apply` complains, the patch must be fitted.

## 2. Put them in

```powershell
foreach ($N in '41-cap-23', '42-cap-10', '43-cap-25', '44-print-the-cap', '45-words') {
  git apply --index "$K\patches\$N.patch"; if ($LASTEXITCODE) { "STOP at $N"; break }
  git commit -q -F "$K\patches\$N.msg"; if ($LASTEXITCODE) { "STOP at $N"; break }; "in: $N" }      # five times "in:"
git status --porcelain                                                # nothing
git rev-parse "HEAD^{tree}"                                           # 1eef98dd69d909e834d4d56a5ab3d2ffc04889b2
```

A warning about one line with white space at its end, at 42, is harmless. 41 has to come first, since 42 and 43 use its files in `Shelf4/Cap`; 44 needs 41 to 43, and 45 needs 44.

## 3. Quick tests, two minutes

```powershell
py -3 -B examples/run_test.py; $LASTEXITCODE                          # last line "0 wrong", then 0
py -3 -B examples/run.py 23-refutation --cap; $LASTEXITCODE           # three lines, the first with "at most 170859 work and 18448 construction", then 0
py -3 -B compiler/check_pins.py | Select-String 'unresolved|"status"'; $LASTEXITCODE      # one line, with "status": "PASS"; then 0
```

## 4. The proofs

Close the browser and all else that is large.

```powershell
"{0:N1} GB free" -f ((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory / 1MB)      # 4.5 or more, else close something first
$env:LEAN_NUM_THREADS = '1'
Set-Location "$WORK\after\reference\lean\E4-shelf"
lake build Shelf4 LoomE4.Decode Shelf.Pell.ShelfAudit Shelf4.Network.Pins Shelf; $LASTEXITCODE      # "Build completed successfully", 0
py -3 -B checks/check.py; $LASTEXITCODE                               # "fingerprints: 175 theorems, 0 moved or new", "kernel again: 313 files passed, from nothing; 13726 proofs", 0
```

**Time and memory.** SOURCE, on Linux, four processors, with other work beside it: the build from nothing 595 s with three threads; the check 271 s, its largest single program 3.7 GB resident, of which compiled files that the system may drop are a part. The new files need 1.8 GB at most while they are built; the largest old one 2.7 GB (SOURCE: the page of the whole list). INFERENCE for the PC with one thread: the build 25 to 45 minutes, the check about 10.

If memory runs out in the middle: `lake build` goes on where it stopped; type it again.

## 5. Take it over

```powershell
Set-Location $REPO
git fetch -q "$WORK\after" caps; $LASTEXITCODE                       # 0
git merge --ff-only FETCH_HEAD; $LASTEXITCODE                        # 0
```

## The way back

| Where you are | Do |
|---|---|
| block 1 to 4 | nothing; the repository was never touched. Take a new folder for the next try |
| taken over, not pushed, nothing on top | `git reset --keep $BASE` |
| pushed | `git revert --no-edit "$BASE..HEAD"`; then `git diff --stat $BASE` prints nothing |
