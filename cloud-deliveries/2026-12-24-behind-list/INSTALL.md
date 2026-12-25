# Install, for a Windows PC with about 6 GB of free memory

PROPOSED. Windows PowerShell 5.1. **On Windows all of it is NOT RUN**, and no PowerShell was at hand here. The script and the tests ran on Linux.

**Before.** The whole list is in the repository. Fitted to its state `e2562bc2` on main `24500252`.

| Steps | What | Needs |
|---|---|---|
| 33 | `check_pins.py` learns the seven digests of the whole list's `a1_once.py`. **Left out by itself if the PC has mended that already** | nothing |
| 34 to 37 | **A**, the run without its list. 37 is a page and is left out if there is no `docs/start/COMPILE.md` | nothing more |
| 38 to 42 | **B**, the proofs from the file. **The five go in together or not at all** | the owner's yes ([OWNER.md](OWNER.md)) |

- One window, these blocks in this order. Behind `#` stands what must be seen; if something else is seen, stop.
- Hold the build slot, the run slot and the memory cap as AGENTS.md says. **For block 4 the cap must be 9 GB**, not its usual 1 GB.
- Never send the output of Git through `>` or a pipe into a file.

**0. Fetch**

~~~powershell
$DIR = 'cloud-deliveries/2026-12-24-behind-list'
$WORK = 'C:\LoomBuild\behind'                                         # a new folder outside the repository, without spaces
$env:PYTHONUTF8 = '1'
New-Item -ItemType Directory $WORK | Out-Null
$REPO = (Get-Location).Path                                           # stand in the root of the repository, on the branch with the whole list
git status --porcelain                                                # nothing
$BASE = git rev-parse HEAD; $BASE                                     # 40 characters: write them down
git fetch -q origin claude/cloud-2026-12-24-behind-list; $LASTEXITCODE        # 0
git archive --format=zip -o "$WORK\d.zip" FETCH_HEAD $DIR; $LASTEXITCODE      # 0
Expand-Archive "$WORK\d.zip" "$WORK\d"
$P = "$WORK\d\cloud-deliveries\2026-12-24-behind-list"
~~~

**1. Put them on a new clone.** The repository isn't touched. Choose ONE line:

~~~powershell
py -3 -B "$P\behind.py" $REPO "$WORK\after"; $LASTEXITCODE            # A and B: "All in. ...", then 0
py -3 -B "$P\behind.py" $REPO "$WORK\after" --only A; $LASTEXITCODE   # A alone, today, without a word from the owner
~~~

The second line that it prints shows the name and address of the commits. **A push makes both public.** B can follow later: the same with `--only B`, a new folder, and the repository as it is then.

**2. The digests**, a minute, for both:

~~~powershell
cd "$WORK\after"
py -3 -B compiler/check_pins.py | Select-String 'unresolved|"different"|"status"'; $LASTEXITCODE      # one line, with "status": "PASS"; then 0
git diff --name-only $BASE HEAD -- compiler/m2/editions compiler/m2/frozen    # nothing: no edition has changed
~~~

**3. A: its tests**

~~~powershell
$D = 'compiler/m2/development'
$OLD = "$WORK\old"; git clone -q $REPO $OLD; git -C $OLD checkout -q $BASE; $LASTEXITCODE      # 0. The tree before
py -3 -B "$P\tools\same_text.py" note $OLD . "$WORK\same"; $LASTEXITCODE      # 13 times "the same", "as expected 13 profiles, both modes", 0. A minute
py -3 -B "$D/plan_runs.py" trees; $LASTEXITCODE                       # plan runs: pass, 0
py -3 -B "$D/plan_runs.py" kept; $LASTEXITCODE                        # plan runs: pass, 0
py -3 -B "$D/writer_refusal.py"; $LASTEXITCODE                        # writer refusal: 291 documents, 0 wrong, 0
foreach ($T in "$D/stream_compare_test.py", "$D/broken_off_test.py", 'compiler/m2/integration/p2_e4_test.py', "$D/test_a1_import.py") { py -3 -B $T; "$T exit $LASTEXITCODE" }      # four times exit 0
foreach ($T in 'a1_once', 'a1_offer', 'a4_ends') { py -3 -B "$D/$T.py" "$WORK\$T" *> "$WORK\$T.txt"; "$T exit $LASTEXITCODE" }      # three times exit 0. These build: allow an hour
~~~

- **`same_text.py` is the one that counts:** with the pinned compiler every program with its list has the same machine text as before.
- **Receipts:** the text of seven units changes, not their machine code. Receipts and plans outside the repository that name such a text, `a1_bundle.py` or `child.c` are made anew, best together with those of step 29 of the whole list.
- `run-note.py` itself runs on Linux or WSL only: `python3 compiler/run_note_test.py ../nt --evaluator EVALUATOR` (last line `all right`, 35 s) and `python3 compiler/linux_compile_test.py EVALUATOR` (`All passed.`).

**4. B: its proofs, one Lean at a time.** Close the browser and all else that is large.

~~~powershell
(Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory / 1MB      # 6 or more. With less: stop, and see below
$env:LEAN_NUM_THREADS = '1'
cd "$WORK\after\reference\lean\E4-shelf"
lake build Shelf4 LoomE4.Decode Shelf.Pell.ShelfAudit Shelf4.Network.Pins Shelf; $LASTEXITCODE      # "Build completed successfully", 0
cd ..\E4
py -3 -B checks\build.py; $LASTEXITCODE                               # "kernel again: 76 files passed, from nothing; 7908 proofs", 0
foreach ($T in 'pins', 'quotes', 'edition3', 'compare', 'later', 'testset') { py -3 -B "checks\$T.py" | Select-Object -Last 1; "$T exit $LASTEXITCODE" }      # six times exit 0
lake env lean checks/Statements.lean; $LASTEXITCODE                   # "statements: 1076, the pinned ones", 0
lake build '@loomE3/LoomE3'; $LASTEXITCODE                            # 0
lake env lean checks/Beside.lean; $LASTEXITCODE                       # 0
lake env lean --run checks/Trees.lean; $LASTEXITCODE                  # "0 on which the two comparisons differ", 0
cd ..\E4-shelf
py -3 -B checks\check.py; $LASTEXITCODE                               # "kernel again: 296 files passed, from nothing; 13551 proofs", 0
~~~

**Memory and time.** SOURCE: measured on Linux, four processors at 2.3 GHz, with other work beside it. *Own* is what one program holds for itself; the 1.5 GB of compiled files that it reads besides can be dropped by the system at any time.

| | Time there | Largest single program |
|---|---|---|
| `lake build`, from nothing, **two** threads | 687 s | **4.9 GB own**, for one file, `FromFile/PrimeRead.lean`, near the end, 40 s; the next is `FromFile/Pell.lean` with 3.1 GB |
| `E4`, `checks\build.py` | 239 s | 1.1 GB |
| `E4-shelf`, `checks\check.py` | SHELF | **5.2 GB own**, the judge |

- One thread makes one Lean at a time. INFERENCE for the PC: the build 25 to 45 minutes, `E4` with its checks 10 to 15, the shelf 10 to 15. **Allow an hour and a half.**
- **So 6 GB free is just enough and no more**, twice: near the end of the build and in the last command. INFERENCE: with a page file on, Windows gets through a short lack, slowly.
- Without B the same check of the whole list held 3.9 GB (SOURCE: its report). B is what makes it tight.

**With less than 6 GB:** all but the last command. The last one is the judge of the shelf. Then it is a decision, not a detail: either it runs on a day with more room, or the run on Linux ([results](results)) counts for it. Don't push B without saying which.

**If memory runs out in the middle:** `lake build` goes on where it stopped; type it again. The last check begins again.

**5. Take it over**

~~~powershell
cd $REPO
git fetch -q "$WORK\after" behind-list; $LASTEXITCODE                 # 0
git merge --ff-only FETCH_HEAD; $LASTEXITCODE                         # 0
~~~

**6. Only with the owner's yes to the sentence, and with B in:**

~~~powershell
git -c core.autocrlf=false apply --index "$P\owner\sentence.patch"; $LASTEXITCODE      # 0. It doesn't fit if questions 3 and 6 both got a no: then leave it
git commit -q -m "Say on the page of the examples what is proved about the file that is run"; $LASTEXITCODE      # 0
~~~

**The way back**

| Where you are | Do |
|---|---|
| block 1 to 4 | nothing; the repository was never touched. Leave the folder, take a new name for the next try |
| taken over, not pushed | `git reset --keep $BASE` |
| pushed, nothing else since | `git revert --no-edit "$BASE..HEAD"`; then `git diff --stat $BASE` prints nothing |
| only A shall go, or only B | revert its steps alone, the last first. A and B share no file |

**If it says**

| | Do |
|---|---|
| `isn't the file that was delivered` | an editor or git changed line ends: block 0 again, in a new folder |
| `before NN: FILE isn't the file that the patch was made for` | the PC changed that file while it put the whole list in. `git log -- FILE`. That step has to be fitted and its tests run again; the other delivery isn't concerned |
| `33-pins: left out` | good: the PC had mended it already |
| `check_pins.py` says `unresolved` with a file | that file came from somewhere else; both deliveries bring no digest in code ([results/digests.txt](results/digests.txt)) |
| a `fingerprint` moved | read the statement. Never write the list anew to make it quiet |
