# Install

PROPOSED. Nothing is installed. This folder takes the place of `2026-12-24-after-the-freeze`: the first twelve patches are the same bytes, four are new at the end, and the owner's nine are ten. **Windows is NOT RUN**, for all of it.

**Before.** As there: edition 4 is frozen; in are the eight patches of last-lines-four, way A of three-proofs-read, `words` of proofs-go and `e3/01` to `e3/05` of proofs-joined. **Not `e3/06`.** If second-lines (playground, 01 to 05) comes too, it must be fitted to *this* series, not to the older one.

**1. Rehearse, any day.** Python 3.9 or later and git. About 30 s:

~~~
py -B apply.py https://github.com/Gregory-Cross/LoomLang.git C:\LoomBuild\r1 --rehearse --owner all
~~~

Its last tree must be the one in REPORT.md.

**2. After the freeze**, with the letters that got a yes, or without `--owner`:

~~~
py -B apply.py PATH-OF-THE-REPOSITORY C:\LoomBuild\after --owner a,b,c
~~~

- PATH: a clone whose current branch is `main`; the script takes that branch, and only what is committed.
- Its second line of output is the name and address that the commits carry. **A push makes both public.** If it is a private address, stop, set another, and start with a new folder.
- It ends with `All in` or with `STOP:` and the reason. After a STOP the clone stays as it is: delete it, or give a new name.

Then test, and in the repository `git fetch C:\LoomBuild\after after-the-freeze` and `git merge --ff-only FETCH_HEAD`.

**3. Test in the new clone.** `py -B` on Windows, `python3 -B` on Linux. EV is the built evaluator.

| | Command | Must end with | On Windows |
|---|---|---|---|
| **0** | in `reference/lean/E3` and `E4`: `checks/pins.py`, `checks/quotes.py`; in `E4`: `checks/edition3.py`. New: **the only ones that notice a word changed in EDITION.md** | exit 0, a second each | yes |
| A | in `reference/lean/E3-shelf`: `checks/check.py --fresh` | `kernel again: 69 files passed` | yes |
| B | the same in `E4-shelf` | `kernel again: 120 files passed` | yes |
| C | after `lake build` there: `checks/check.py --faults`, in both | 85 of 85; 74 of 74 `as they should be` (68 without b) | yes |
| D | in `reference/lean/E3` and `E4`: `checks/build.py --fresh`, then `checks/faults.py build` | `axioms, read from outside: … passed` and `kernel again: … passed`; all noticed | yes |
| E | `examples/run.py all --evaluator EV` | 48 `MATCH` (30 without b) | yes |
| F | `compiler/m2/development/layout_writer_test.py`, then with `--faults` | `0 wrong`; `20 of 20` | yes |
| G | `compiler/m2/development/a4_real.py NEW_FOLDER EV` | `PASS 12 runs of 12 due` | no, needs gcc on Linux |
| H | `compiler/linux_compile_test.py EV` | `All passed.` | no |
| I | `docs/start/check_pages.py` | `… as printed, 0 not`: 455 with all, 273 with none of the owner's | no |
| J | with i: first RUN.md's `build` into `../loom-linux`, then `docs/start/prove/check_page.py` | `as they say` | no |

**C in halves side by side** (`part_of_faults.py` of the older delivery): run `checks/check.py` once first, and start the halves a minute apart. Here two started at the same moment, and one said "this folder fails as it is".

The least before a push: 0, A, B, D's build, E and F on the PC, G to I on any Linux. Times and what may run side by side: as in the older INSTALL.md; REPORT.md has those of this run.

**A difference**

| It says | Do |
|---|---|
| `isn't the file that was delivered` | git or an editor changed line ends. Take the folder anew from `git archive` or as a ZIP |
| `before NN: FILE isn't the file that the patch was made for` | look at `git log -- FILE`. If only words changed, that patch has to be fitted and its tests run again. **If a price or an operation changed, stop everything** |
| `the visitors' pages aren't those …` | the series is in and right. It now names each page that differs and the owner's patches that touch it. Those have to be fitted |
| 0 fails after the freeze | the freeze changed the edition's page. Read what changed, then write its digest into `reference/lean/E4/checks/pins.json` |
| `after NN: FILE came out differently` | never expected: keep the clone, report it |
| a `fingerprint` moved | read the statement. Never write the list anew to make it quiet |

**If the owner says no**

| To | Then |
|---|---|
| a, two editions | README.md goes on calling edition 3 the newest, which is false from the day of the freeze, while b, f and g speak of edition 4. **Take a whenever one of them goes in** |
| b, five programs | c, f and h fall away too. The proofs stay. The shelf's page keeps "none is proved", which is out of date |
| c, h | the shelf stays one table; `run.py` stops at 10,000,000 |
| d, e, f, i | that page or passage isn't there |
| g, compiling | the script stays, as a tool for the team |
| j, ways to the proofs | the pages 02 to 09 and 11 to 13 say nothing of their proofs |

**Leave out the end**: `--until N` stops after patch N, for any N from 1 to 15, and then none of the owner's can go in. **Back:** nothing is pushed: delete the clone. After a push: `git revert`, the last one first.
