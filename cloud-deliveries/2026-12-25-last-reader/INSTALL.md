# Install on a Windows PC with 6 GB of free memory: what comes on top of last-fit

PROPOSED. Windows PowerShell 5.1. **On Windows all of it is NOT RUN**, nor was PowerShell at hand; the same steps ran on Linux with git and Python.

**Before.** The PC has run last-fit's blocks for A, B and C, and its commits are on local main. This page repeats none of them. If a part is not in yet, `join.py` brings it too (block 1 shows it), and then last-fit's block for that part has to be run as well.

| Steps | What | The PC must run |
|---|---|---|
| 71 to 76 | caps for programs 10, 23 and 25, `run.py --cap` | blocks 2 and 3 |
| 81, 83 | the second set of edition 4, 128 starts | block 2 |
| 84 | QUESTIONS.md beside the frozen page | block 2 |
| 91, 92 | the front pages; two sentences on the evaluator in Rust | block 2 |

82, nnevess's reading, is left out: it waits for its author's yes. It is patch 02 of the branch `ten-places`, unchanged. It applies after 81.

- One window, the blocks in this order. Behind `#` stands what must be seen. **Anything else: stop.**
- Hold the build slot, the run slot and the memory cap as AGENTS.md says. For block 3 the cap must be **6 GB**, not its usual 1 GB.
- Never send the output of Git through `>` or a pipe into a file.

**0. Fetch**, a minute

~~~powershell
$env:PYTHONUTF8 = '1'
$DIR = 'cloud-deliveries/2026-12-25-last-reader'
$WORK = 'C:\LoomBuild\reader'                                         # a new folder outside the repository, without spaces
$LAST = 'C:\LoomBuild\last\after'                                     # last-fit's clone, where its proofs are built
$REPO = (Get-Location).Path                                           # stand in the root of the repository, on main
New-Item -ItemType Directory $WORK | Out-Null
git status --porcelain                                                # nothing
$BASE = git rev-parse HEAD; $BASE                                     # 40 characters: write them down
git fetch -q origin claude/cloud-2026-12-25-last-reader; $LASTEXITCODE        # 0
git archive --format=zip -o "$WORK\d.zip" FETCH_HEAD $DIR; $LASTEXITCODE      # 0
Expand-Archive "$WORK\d.zip" "$WORK\d"
$P = "$WORK\d\cloud-deliveries\2026-12-25-last-reader"
~~~

**1. Put them on a new clone**, a minute. The repository isn't touched.

~~~powershell
py -3 -B "$P\join.py" $REPO "$WORK\after"; $LASTEXITCODE              # "in already: 41 42 43 44 45 51 .. 56 61 .. 67", eleven lines from 71 to 92, "All in. ...", then 0
~~~

- The second line shows the name and address of the new commits. **A push makes both public.**
- With last-fit on `453d10ca` and nothing else, the last tree is `4a7e74b1e09a48f2c4d35f3eb2e63fcfd08ca297`. On another main it is another one, and that is no fault.
- "is in SOURCE by halves": main changed a file of A, B or C since, or only some of its steps are in. Then nothing was done; `git log -- FILE` tells which.

**2. The quick tests**, five minutes, no Lean. `$IMAGES` is the folder with `regular`, with slashes.

~~~powershell
cd "$WORK\after"
git diff --name-only $BASE HEAD -- compiler/m2/editions compiler/m2/frozen reference/lean/E3 reference/lean/E3-shelf reference/lean/E4 reference/lean/E4-text
#   two lines: compiler/m2/editions/E4/QUESTIONS.md and compiler/m2/editions/E4/WORDS.md. Neither is frozen
py -3 -B compiler/check_pins.py | Select-String 'unresolved|"status"'; $LASTEXITCODE      # one line, with "status": "PASS"; then 0
py -3 -B "$P\checks\forms.py" . | Select-Object -Last 1               # "439 rows, 0 faults of form"
py -3 -B examples/run_test.py | Select-Object -Last 1                 # "0 wrong"
py -3 -B examples/run.py 23-refutation --cap; $LASTEXITCODE           # three lines, the first with "at most 170859 work and 18448 construction", then 0
py -3 -B compiler/m2/editions/E4/tests/run.py --check                 # whole: 895 documents, 509 in the small set
py -3 -B compiler/m2/development/e4_gaps.py --cmd "$IMAGES/regular/evaluator.exe {key} {observer} program-stdin {bytes}"     # "starts": 128, "runs": 256, ... "failed": []
py -3 -B compiler/m2/development/a4_page.py                           # "failed": []
~~~

If there is an hour for a build: `py -3 -B compiler/m2/development/e4_gaps.py "$WORK\programs"` must end with `"failed": []`. It holds the 128 starts against compiled programs. It isn't needed for the merge.

**3. The proofs of the caps.** Close the browser and all else that is large.

~~~powershell
"{0:N1} GB free" -f ((Get-CimInstance Win32_OperatingSystem).FreePhysicalMemory / 1MB)      # 6 or more for the last command, 3 for the build
$env:LEAN_NUM_THREADS = '1'
foreach ($F in 'E3', 'E3-shelf', 'E4', 'E4-shelf') { robocopy "$LAST\reference\lean\$F\.lake" "$WORK\after\reference\lean\$F\.lake" /E /NFL /NDL /NJH /NJS /NP | Out-Null; "$F $LASTEXITCODE" }      # four numbers below 8: robocopy's way to say that it went well
cd "$WORK\after\reference\lean\E4-shelf"
lake build Shelf4 LoomE4.Decode Shelf.Pell.ShelfAudit Shelf4.Network.Pins Shelf; $LASTEXITCODE      # "Build completed successfully", 0
py -3 -B checks\check.py; $LASTEXITCODE                               # "fingerprints: 189 theorems, 0 moved or new" and "kernel again: 333 files passed, from nothing; 14908 proofs, on Lean's three axioms at most", 0
~~~

| | Linux, one thread | Most memory | INFERENCE for the PC |
|---|---|---|---|
| `lake build`, the new files only | 156 s | 1.8 GB (SOURCE: caps-read) | 5 to 10 minutes |
| `checks\check.py` | 441 s, with other work beside it | 5.4 GB, the judge (SOURCE: last-fit; there are 37 more files now, so somewhat more is possible) | 20 to 30 minutes |


- The folder of last-fit is gone, or its block 4 never ran? Leave the line with `robocopy` out: everything is then built from nothing, with last-fit's time and memory (up to 4.9 GB for one file).
- **If Lean ends without a message, memory ran out.** That is no finding about a proof. Free some and type the same command again; what is built stays.
- With less than 6 GB free: all but the last command. Then the run on Linux counts for that one ([results](results)). That is a decision: say so before the push.
- E4 and E4-text aren't run again: no step from 71 on touches a file of theirs.

**4. Take it over**

~~~powershell
cd $REPO
git fetch -q "$WORK\after" last-series; $LASTEXITCODE                 # 0
git merge --ff-only FETCH_HEAD; $LASTEXITCODE                         # 0
~~~

**The way back**

| Where you are | Do |
|---|---|
| block 0 to 3 | nothing; the repository was never touched. Take a new folder for the next try |
| taken over, not pushed | `git reset --keep $BASE` |
| pushed, nothing else since | `git revert --no-edit "$BASE..HEAD"`; then `git diff --stat $BASE` prints nothing |
| only the front pages shall go | revert 91 alone |
| only QUESTIONS.md shall go | revert 84 alone |
| only the caps shall go | revert 76, 75, 74, 73, 72, 71 in this order |
