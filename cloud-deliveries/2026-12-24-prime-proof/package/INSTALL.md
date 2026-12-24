# Install the proofs about programs 06 and 08

**First** the page of `cloud-2026-12-23-three-installs`, commits 07 to 11 at least (without its commit 04: main has it). Then the patches of this folder, in order, one commit each, with the message in the file `NN.msg`.

| Patch | What | Who says yes |
|---|---|---|
| 01 | `Shelf/Meaning.lean`, `Shelf/Reading.lean`: the tool, for any program | |
| 02 | `Shelf/Double.lean`: program 06 | |
| 03 | `Shelf/Prime/`: program 08 | |
| 04 | the folder's check (four programs, seventeen faults) and README | |
| 05 | list of theorems and README of `reference/lean/E3` | |
| 06 | one sentence in `examples/README.md` | owner |
| 07 | one sentence on the page of program 08: what is proved | owner |
| 08 | one sentence on the page of program 08: whose criterion it is | owner |
| 09 | one sentence on the page of program 06 | owner |
| 10 | one sentence on the front page | owner |

Each of 06 to 10 also goes in without the others, after 05. If commit 12 of the three installs was left out, take `10-without-install-12.patch` in place of `10-front-page.patch`.

```powershell
$P = '<this folder>'
git apply --index "$P\01-value-of-a-program.patch"; git commit -q -F "$P\01.msg"      # and so on
```

After 05, in `reference/lean/E3-shelf`:

```powershell
py -3 -B checks\check.py            # four lines "is that of the theorems"; kernel again: 54 files passed
py -3 -B checks\check.py --faults   # 17 of 17 faults noticed
```

In `reference/lean/E3`: `checks\quotes.py` and `checks\pins.py` as on the other page; nothing that they or the build look at has changed but the two pages.

Back: `git revert` the commits, the last one first.

NOT RUN: Windows.
