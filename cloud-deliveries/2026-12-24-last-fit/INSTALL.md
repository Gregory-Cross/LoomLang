# Install, for a Windows PC with about 6 GB of free memory

PROPOSED. Windows PowerShell 5.1, one Lean at a time. **On Windows all of it is NOT RUN**, and no PowerShell was at hand here; the script and the checks ran on Linux.

**Before.** Main is at `e4a12b5d` or later. This takes the place of the INSTALL pages of behind-list and of text-folder-read: don't use their scripts, they stop on today's main or leave the weaker judge in.

| Part | Steps | Goes in when | The PC must run first |
|---|---|---|---|
| **A**, a run without its list | 41 to 45 | now: the owner wants it | blocks 2 and 3. No Lean. About an hour, nearly all of it the three builds at its end |
| **B**, a yes proved from the file | 51 to 56 | after the owner's yes | blocks 2 and 4. About an hour and a half; 6 GB free, twice |
| **C**, the theorem on C texts | 61 to 67 | after the owner's yes | blocks 2 and 5. About half an hour; 3 GB free for the theorem, 6 GB for all texts |

They share no file. Take one, two or three, in any order; **the steps of one part go in together**. Never 61 without 62 to 65.

- One window, these blocks in this order. Behind `#` stands what must be seen; if something else is seen, stop.
- Hold the build slot, the run slot and the memory cap as AGENTS.md says. For blocks 4 and 5 the cap must be **9 GB**, not its usual 1 GB.
- Never send the output of Git through `>` or a pipe into a file.
- **Lists of folders:** what PowerShell and Python list has backslashes, what Git lists has slashes. So compare paths only in Git's list, as below. A search for `reference/lean` in a list of PowerShell finds nothing and looks like a good answer.

**0. Fetch**

~~~powershell
$DIR = 'cloud-deliveries/2026-12-24-last-fit'
$WORK = 'C:\LoomBuild\last'                                           # a new folder outside the repository, without spaces
$env:PYTHONUTF8 = '1'
New-Item -ItemType Directory $WORK | Out-Null
$REPO = (Get-Location).Path                                           # stand in the root of the repository, on main
git status --porcelain                                                # nothing
$BASE = git rev-parse HEAD; $BASE                                     # 40 characters: write them down
git merge-base --is-ancestor e4a12b5d42c3ba3f624e17a7b81fc308b78a1b55 HEAD; $LASTEXITCODE      # 0
git fetch -q origin claude/cloud-2026-12-24-last-fit; $LASTEXITCODE           # 0
git archive --format=zip -o "$WORK\d.zip" FETCH_HEAD $DIR; $LASTEXITCODE      # 0
Expand-Archive "$WORK\d.zip" "$WORK\d"
$P = "$WORK\d\cloud-deliveries\2026-12-24-last-fit"
~~~

**1. Put them on a new clone.** The repository isn't touched. Choose ONE line:

~~~powershell
py -3 -B "$P\fit.py" $REPO "$WORK\after" --only A; $LASTEXITCODE      # A alone, today: "All in. ...", then 0
py -3 -B "$P\fit.py" $REPO "$WORK\after" --only AB; $LASTEXITCODE     # after a yes to B. Or AC, BC, ABC, B, C
~~~

- The second line that it prints says on which commit; the third shows the name and address of the new commits. **A push makes both public.**
- On main `e4a12b5d` itself the last tree must be: A `788b3e28`, B `9a648392`, C `62de16f3`, AB `369ea7af`, AC `d0abe31f`, BC `0d0c6a20`, ABC `5b61745f`. On a later main it is another one, and that is no fault.
- A part can follow later: the same with a new folder, and the repository as it is then.

**2. The digests**, a minute, for each part:

~~~powershell
cd "$WORK\after"
py -3 -B compiler/check_pins.py | Select-String 'unresolved|"different"|"status"'; $LASTEXITCODE      # one line, with "status": "PASS"; then 0
git diff --name-only $BASE HEAD -- compiler/m2/editions compiler/m2/frozen reference/lean/E3 reference/lean/E3-shelf      # nothing
git diff --name-only $BASE HEAD | ForEach-Object { ($_ -split '/')[0..2] -join '/' } | Sort-Object -Unique
# A: compiler/..., docs/start/...     B: examples/README.md, reference/lean/E4, reference/lean/E4-shelf     C: README.md, reference/lean/E4-text, reference/lean/WHAT-IS-CHECKED.md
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

- **`same_text.py` is the one that counts:** with the pinned compiler, every program with its list has the same machine text as before.
- Receipts and plans outside the repository that name the text of a changed unit, `a1_bundle.py` or `child.c` are made anew: the text of seven units changes, not their machine code.
- `run-note.py` itself runs on Linux or WSL only. There: `python3 compiler/run_note_test.py ../nt --evaluator EVALUATOR` (`all right`) and `python3 compiler/linux_compile_test.py EVALUATOR` (`All passed.`).

**4. B: its proofs.** Close the browser and all else that is large.

~~~powershell
(Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory / 1MB      # 6 or more. With less: see below
$env:LEAN_NUM_THREADS = '1'
cd "$WORK\after\reference\lean\E4-shelf"
lake build Shelf4 LoomE4.Decode Shelf.Pell.ShelfAudit Shelf4.Network.Pins Shelf; $LASTEXITCODE      # "Build completed successfully", 0
cd ..\E4
py -3 -B checks\build.py; $LASTEXITCODE                               # "fingerprints: 154 theorems, 0 moved or new" and "kernel again: 76 files passed, from nothing; 7908 proofs", 0
foreach ($T in 'pins', 'quotes', 'edition3', 'compare', 'later', 'testset') { py -3 -B "checks\$T.py" | Select-Object -Last 1; "$T exit $LASTEXITCODE" }      # six times exit 0
lake env lean checks/Statements.lean; $LASTEXITCODE                   # "statements: 1076, the pinned ones", 0
lake build '@loomE3/LoomE3'; $LASTEXITCODE                            # 0
lake env lean checks/Beside.lean; $LASTEXITCODE                       # 0
lake env lean --run checks/Trees.lean; $LASTEXITCODE                  # "0 on which the two comparisons differ", 0
cd ..\E4-shelf
py -3 -B checks\check.py; $LASTEXITCODE                               # "fingerprints: 182 theorems, 0 moved or new" and "kernel again: 296 files passed, from nothing; 13551 proofs", 0
~~~

**5. C: its proofs.** Of the repository's pages also `README.md` and `WHAT-IS-CHECKED.md` change.

~~~powershell
$env:LEAN_NUM_THREADS = '1'
cd "$WORK\after\reference\lean\E4-text"
Test-Path checks\judge.py, checks\Judge.lean, ..\E3\checks\judge.py   # False, False, True: there is one judge, main's
py -3 -B checks\check.py; $LASTEXITCODE                               # the four lines below, 0
~~~

| Must be seen | On Linux: time, most memory |
|---|---|
| `texts: 18, all as the compiler writes them` | 1 s |
| `build: passed in ..` | 2 min, 2.9 GB. On a tree where block 4 ran, less |
| `Text: kernel again: 23 files passed, from nothing; 2805 proofs, on Lean's three axioms at most` (the same with B in and without) | 1 min, 2.8 GB |
| `fingerprints: 25 theorems, 0 moved or new`. **The 25 counts**: a theorem that is off the list isn't missed otherwise | |

**That is the whole theorem, and four texts. With less than 6 GB free stop here**, and say so in the commit of the day. Else:

~~~powershell
py -3 -B checks\check.py --texts; $LASTEXITCODE                       # besides: "tool: 22 pairs, each as it must be", "audit: passed", 53 theorems, 0
~~~

About 11 minutes there. **If `tool:` says WRONG, stop, and don't build `Texts` by hand:** `decide` then takes up to 14 GB before it fails. Leave the `faults.py` of this folder to a Linux machine: it makes links that Windows allows only to an administrator.

**Memory and time.** *Own* is what one program holds for itself; compiled files that it reads besides can be dropped by the system at any time.

| | Time on Linux | Largest single program, own |
|---|---|---|
| B, `lake build` from nothing | 687 s with two threads (SOURCE: behind-list) | **4.9 GB**, one file near the end, `FromFile/PrimeRead.lean` |
| B, `E4`, `checks\build.py`, on one processor | 290 s | 2.0 GB, compiled files included |
| B, `E4-shelf`, `checks\check.py`, on one processor | 450 s | **5.4 GB**, the judge |
| C, `checks\check.py`, then with `--texts` | 181 s, then 678 s | 2.9 GB, then **5.6 GB** (`Three`), compiled files included; own 3.8 GB |

- INFERENCE for the PC, with one thread: B 60 to 90 minutes, C 20 to 40.
- **6 GB is just enough and no more** for the end of the build of B, for the judge of the shelf and for `Three` in C. With a page file on, Windows gets through a short lack, slowly.
- **If Lean ends without a message, memory ran out.** That is no finding about a proof: here it happened too, when three ran beside each other. Free some and type the same command again; what is built stays.
- **With less than 6 GB for B:** all but the last command of block 4. Then it is a decision, not a detail: either that one runs on a day with more room, or the run on Linux ([results](results)) counts for it. Say which before B is pushed.

**6. Take it over**

~~~powershell
cd $REPO
git fetch -q "$WORK\after" last-fit; $LASTEXITCODE                    # 0
git merge --ff-only FETCH_HEAD; $LASTEXITCODE                         # 0
~~~

**The way back**

| Where you are | Do |
|---|---|
| block 1 to 5 | nothing; the repository was never touched. Leave the folder, take a new name for the next try |
| taken over, not pushed | `git reset --keep $BASE` |
| pushed, nothing else since | `git revert --no-edit "$BASE..HEAD"`; then `git diff --stat $BASE` prints nothing |
| only one part shall go | revert its steps alone, the last first. No part shares a file with another |
| only the sentence of B shall go | revert 56 alone |

**If it says**

| | Do |
|---|---|
| `isn't the file that was delivered` | an editor or Git changed line ends: block 0 again, in a new folder |
| `before NN: FILE isn't the file that the patch was made for` | main changed that file since `e4a12b5d`. `git log -- FILE`. That part has to be fitted and its checks run again; the others aren't concerned |
| `SOURCE's last commit has no ..` | it isn't today's main |
| `check_pins.py` says `unresolved` with a file | that file came from somewhere else; the three parts bring no digest in code |
| `this is Lean ..` from the judge | another Lean stands first on the path than the one that `lean-toolchain` names |
| a fingerprint moved | read the statement. Never write the list anew to make it quiet |
