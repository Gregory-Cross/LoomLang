# Install

PROPOSED. Nothing is installed. Times: Linux, four processors, other work beside. **Windows is NOT RUN**, for all of it.

**Before.** Edition 4 is frozen; in are the eight patches of last-lines-four, way A of three-proofs-read, `words` of proofs-go and `e3/01` to `e3/05` of proofs-joined. **Not `e3/06`**: if it is in, `git revert` it first. Nothing else of the deliveries in [01-TABLE.md](01-TABLE.md).

**1. Rehearse, any day, also before the freeze.** Python 3.9 or later and git; no shell. About 15 s:

~~~
py -B apply.py https://github.com/Gregory-Cross/LoomLang.git C:\LoomBuild\r1 --rehearse --owner all
~~~

**2. After the freeze.** With the letters that the owner said yes to, or without `--owner`:

~~~
py -B apply.py PATH-OF-THE-REPOSITORY C:\LoomBuild\after --owner a,b,c
~~~

It makes a new clone and touches nothing else. It stops at the first difference and says where. The commits are on the branch `after-the-freeze`; after the tests: `git fetch C:\LoomBuild\after after-the-freeze`, then `git merge --ff-only FETCH_HEAD`.

**3. Test in the new clone.** `py -B` on Windows, `python3 -B` on Linux. EV is the built evaluator.

| | Command | Must end with | Here | On Windows |
|---|---|---|---:|---|
| A | in `reference/lean/E3-shelf`: `checks/check.py --fresh` | `kernel again: … passed` | 8 min 30 s | yes |
| B | the same in `E4-shelf` | the same | 12 min | yes |
| C | after `lake build` there: `checks/check.py --faults`, in both | 85 of 85, 69 of 69 `as they should be` (64 of 64 without b) | 24 and 23 min in two runs each | yes |
| D | in `reference/lean/E3` and `E4`: `checks/build.py --fresh`, then `checks/faults.py "each other"`; in `E4` also `checks/edition3.py` | `kernel again: … passed`; `1 noticed of 1`; exit 0 | 8 min from nothing, 2 min | yes |
| E | `examples/run.py all --evaluator EV` | 46 `MATCH` (30 without b) | 19 s | yes |
| F | `compiler/m2/development/layout_writer_test.py`, then with `--faults` | `0 wrong`; `20 of 20` | 23 s, 1 min | yes |
| G | `compiler/m2/development/a4_real.py NEW_FOLDER EV` | `PASS 12 runs of 12 due` | 9 s | no, needs gcc on Linux |
| H | `compiler/linux_compile_test.py EV` | `All passed.` | 7 s | no |
| I | `docs/start/check_pages.py` | `162 as printed, 0 not` with all patches, 99 with none of the owner's | 2 min | no |
| J | with i: `docs/start/prove/check_page.py` | `as they say` | 26 s | no |

**At the same time:** A and B, if 6 GB are free; E to I beside them. C only after A and B have passed, in halves side by side: `checks/part_of_faults.py FOLDER 0 2` and `… 1 2` of this delivery. All of it takes about an hour and a half. No native build beside the Lean checks. The least before a push: A, B, E, F on the PC, G to I on any Linux.

**A difference**

| It says | Do |
|---|---|
| `isn't the file that was delivered` | git or an editor changed line ends. Take the folder anew from `git archive` or as a ZIP |
| `before NN: FILE isn't the file that the patch was made for` | main isn't the base: look at `git log -- FILE`. If the freeze changed only words, that patch has to be fitted, and its tests run again. **If a price or an operation changed, stop everything**: prices stand in proofs, `answers.json` and pages |
| `the visitors' pages aren't those …` | the series is in and right. The owner's patches wait until somebody has compared README.md, `docs/start` and `examples` |
| `after NN: FILE came out differently` | never expected: keep the clone, report it |
| a `fingerprint` moved | read the statement. Never write the list anew to make it quiet |

**If the owner says no**

| To | Then |
|---|---|
| a, two editions | README.md goes on calling edition 3 the newest, which is false from the day of the freeze |
| b, five programs | c, f and h fall away too. The proofs stay, and the check says which programs the shelf lacks |
| c, h | the shelf stays one table; `run.py` stops at 10,000,000 |
| d, e, f, i | that page or passage isn't there. Nothing else changes |
| g, compiling | the script stays, as a tool for the team. README.md goes on saying that the compiler can't be built from a clone |

**Leave out 12**: `--until 11`; then i falls away. **Back:** nothing is pushed: delete the clone. After a push: `git revert` of the commits, the last one first.
