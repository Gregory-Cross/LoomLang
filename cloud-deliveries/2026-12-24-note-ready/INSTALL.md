# Install

PROPOSED. For **Windows PowerShell 5.1**. **On Windows all of it is NOT RUN**, and no PowerShell was at hand here. On Linux the same git commands ran: patches in, tests, and back to the same tree.

**Before.** The [whole list](https://github.com/Gregory-Cross/LoomLang/tree/claude/cloud-2026-12-24-whole-list/cloud-deliveries/2026-12-24-whole-list) goes in first. Fitted to its state `e2562bc2`.

| Patch | Needs | Changes |
|---|---|---|
| `1-without-list` | the whole list's series, 01 to 32 | the bundler and the runtime. **No image with its list changes** |
| `2-run-note` | 1 | the command, its test, and `linux-compile.py`, which gives two of its parts to both |
| `3-page` | 2, and the owner's yes to question 7 of the whole list (else the page isn't there) | one section, one line of the check of the pages |

- Run the blocks in one window, in the root of the clone that holds the whole list, on the branch that shall get the patches. Behind `#` stands what must be seen; if something else is seen, stop.
- Hold the build slot, the run slot and the memory cap as AGENTS.md says.
- Never send the output of Git through `>` or a pipe into a file.

**0. Fetch**

~~~powershell
$DIR = 'cloud-deliveries/2026-12-24-note-ready'
$WORK = 'C:\LoomBuild\note'                                           # a new folder outside the repository, without spaces
$env:PYTHONUTF8 = '1'
git status --porcelain                                                # nothing
$BASE = git rev-parse HEAD; $BASE                                     # 40 characters: write them down
New-Item -ItemType Directory $WORK | Out-Null
git fetch -q https://github.com/Gregory-Cross/LoomLang claude/cloud-2026-12-24-note-ready; $LASTEXITCODE      # 0
git archive --format=zip -o "$WORK\d.zip" FETCH_HEAD $DIR; $LASTEXITCODE      # 0
Expand-Archive "$WORK\d.zip" "$WORK\d"
$P = "$WORK\d\$DIR"
Get-Content "$P\patches\SHA256SUMS" | ForEach-Object { $H, $F = $_ -split '\s+', 2; if ((Get-FileHash "$P\patches\$F" -Algorithm SHA256).Hash -eq $H) { "OK $F" } else { "WRONG $F" } }      # three times OK
'machine', 'runtime', 'integration' | ForEach-Object { git rev-parse --short=7 "HEAD:compiler/m2/$_" }      # 3d9c61e, cbc2274, d90c98a
$OLD = "$WORK\old"; git clone -q . $OLD; git -C $OLD checkout -q $BASE; $LASTEXITCODE      # 0. A clone that keeps the tree before the patches
~~~

If the three names differ, somebody changed the compiled path since: the patches must be fitted and tested anew.

**1. Put them in.** Leave out `3-page` if the page `docs/start/COMPILE.md` isn't there.

~~~powershell
foreach ($N in '1-without-list', '2-run-note', '3-page') {
  git -c core.autocrlf=false apply --index "$P\patches\$N.patch"; if ($LASTEXITCODE) { "STOP: $N doesn't apply"; break }
  git commit -q -F "$P\messages\$N.txt"; if ($LASTEXITCODE) { "STOP: $N isn't committed"; break }
  "in: $N"
}                                                                     # in: 1-without-list, in: 2-run-note, in: 3-page
git status --porcelain                                                # nothing
git diff --name-only $BASE HEAD -- compiler/m2/editions               # nothing: no edition has changed
'machine', 'runtime', 'integration' | ForEach-Object { git rev-parse --short=7 "HEAD:compiler/m2/$_" }      # 2090b02, e1bc880, d0e620c
~~~

**2. Test**

~~~powershell
$D = 'compiler/m2/development'
py -3 -B "$P\tools\same_text.py" note $OLD . "$WORK\same"; $LASTEXITCODE            # 13 times "the same", "as expected 13 profiles, both modes", 0
py -3 -B "$D/plan_runs.py" trees; $LASTEXITCODE                       # plan runs: pass, 0
py -3 -B "$D/plan_runs.py" kept; $LASTEXITCODE                        # plan runs: pass, 0
py -3 -B "$D/writer_refusal.py"; $LASTEXITCODE                        # writer refusal: 291 documents, 0 wrong, 0
py -3 -B "$D/stream_compare_test.py"; $LASTEXITCODE                   # OK, 0
py -3 -B "$D/broken_off_test.py"; $LASTEXITCODE                       # OK, 0
py -3 -B compiler/m2/integration/p2_e4_test.py; $LASTEXITCODE         # OK, 0
foreach ($T in 'a1_once', 'a1_offer', 'a4_ends') { py -3 -B "$D/$T.py" "$WORK\$T" *> "$WORK\$T.txt"; "$T exit $LASTEXITCODE" }      # three times exit 0
py -3 -B "$D/test_a1_import.py"; $LASTEXITCODE                        # 0
py -3 -B compiler/check_pins.py; $LASTEXITCODE                        # 0. On Linux it can't finish, with or without the patches
~~~

`same_text.py` is the one that counts: with the pinned compiler, each unit of a program with its list comes out as the same machine text as before. The four that build (`a1_once`, `a1_offer`, `a4_ends`, `test_a1_import`) are NOT RUN by me on any system.

**Receipts.** The text of seven units changes, though not their machine code. So each receipt or plan outside the repository that names the text of a unit, or `a1_bundle.py` or `child.c`, is made anew. Step 29 of the whole list asks for the same, so **do both on one day**. No digest inside the repository changes: I looked for the SHA-256 (LF and CRLF) and the Git name of each changed file.

**On Linux, or in WSL,** with the evaluator built as the page RUN.md says:

~~~sh
python3 compiler/run_note_test.py ../nt --evaluator ../loom-linux/evaluator          # last line: all right; 15 seconds
python3 compiler/linux_compile_test.py ../loom-linux/evaluator                       # last line: All passed.
python3 docs/start/check_pages.py                                                    # last line: 741 as printed, 0 not
~~~

The number 741 is for a yes to every question of the whole list; with fewer pages it is smaller. `0 not` is what counts.

**3. Back**

- **Stopped before a commit:** `git apply --index -R "$P\patches\NAME.patch"` if it had gone in; then `git status --porcelain` prints nothing.
- **Committed, not pushed:** `git reset --keep $BASE`.
- **Pushed:** `git revert --no-edit "$BASE..HEAD"`, if nothing else has come since; then `git diff --stat $BASE` prints nothing. Tried on Linux: the same tree as before. The patches can also go one by one, the last first.
