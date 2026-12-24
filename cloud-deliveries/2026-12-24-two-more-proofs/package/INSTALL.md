# Install the proofs about programs 11 and 13

**First** the page of `cloud-2026-12-23-three-installs` (commits 07 to 11 at least; its 12 for the front page), then the ten patches of `cloud-2026-12-24-prime-proof`. This package uses their files `Shelf/Meaning.lean` and `Shelf/Reading.lean` and changes neither. Then the patches of this folder, in order, one commit each, with the message in the file `NN.msg`.

| Patch | What | Who says yes |
|---|---|---|
| 01 | `Shelf/Loops.lean`: comparisons, loops, sums and rows; for any program | |
| 02 | `Shelf/Code/`: program 13 | |
| 03 | `Shelf/Planar/`: program 11 | |
| 04 | the folder's check (six programs, twenty-nine faults) and README | |
| 05 | list of theorems and README of `reference/lean/E3` | |
| 06 | one sentence in `examples/README.md`: programs 11 and 13 | owner |
| 07 | one sentence on the page of program 13 | owner |
| 08 | the sentence on the page of program 11, with the step that isn't proved | owner |
| 09 | one sentence on the front page: program 13 | owner |
| 10 | one sentence on the front page: program 11, with the step that isn't proved | owner |

06, 07, 08 and 09 each go in without the others, after 05. 10 needs 09. 06 needs patch 06 of the prime proof, and 09 its patch 10 on commit 12 of the installs; if the owner left one of these out, the sentence has to be put in by hand.

```powershell
$P = '<this folder>'
git apply --index "$P\01-loops.patch"; git commit -q -F "$P\01.msg"      # and so on
```

After 05, in `reference/lean/E3-shelf`:

```powershell
py -3 -B checks\check.py            # six lines "is that of the theorems"; kernel again: 63 files passed
py -3 -B checks\check.py --faults   # 29 of 29 faults noticed
```

In `reference/lean/E3` only two pages change; `checks\quotes.py` and `checks\pins.py` as on the other page.

Back: `git revert` the commits, the last one first.

NOT RUN: Windows.
