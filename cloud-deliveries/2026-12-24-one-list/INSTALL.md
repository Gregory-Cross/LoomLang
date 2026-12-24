# Install

PROPOSED. Nothing is installed. **Windows is NOT RUN**, for all of it. This folder takes the place of `third-reader`, `for-visitors` and `script-and-names`, and of all that third-reader replaced: everything of theirs that goes in is in here. Don't install any of them beside it, nor `visitor/` of guard-exit. The list with digests, needs and questions: [LIST.md](LIST.md).

**Before.** The list is made for main at `9100b7f1`, where twelve of the older base patches are in already (three-proofs-read and `words`). Two groups must follow before it, from `before` in [plan.json](plan.json): the ten of last-form with the freeze of edition 4, and `e3/01` to `e3/05` of proofs-joined. **Not `e3/06`.** All fifteen go onto main of today without a change: tried. With last-form's eleventh patch, the mends in the words of the page, the list goes on too: tried, and `pins.py` and `quotes.py` pass there.

**1. Rehearse, any day.** Python 3.9 or later and git:

~~~
py -B apply.py https://github.com/Gregory-Cross/LoomLang.git C:\LoomBuild\r1 --rehearse --owner all
~~~

The last trees must be those in LIST.md. Without `--owner` it ends after 23.

**2. After the freeze**, with the letters that got a yes, or without `--owner`:

~~~
py -B apply.py PATH-OF-THE-REPOSITORY C:\LoomBuild\after --owner a,b,k,p
~~~

- PATH: a clone whose current branch is `main`. Only what is committed counts.
- The first line shows the name and address that the commits carry. **A push makes both public.** If the address is private, stop, set another, and start with a new folder.
- It ends with `All in`, or with `STOP:` and the reason. After a STOP nothing is spoilt: delete the new clone. `--list a,b,k` only shows which patches the letters bring.

Then test, and in the repository `git fetch C:\LoomBuild\after after-the-freeze` and `git merge --ff-only FETCH_HEAD`.

**3. Test in the new clone.** EV is the built evaluator.

| | Command | Must end with | On Windows |
|---|---|---|---|
| 0 | in `reference/lean/E3` and `E4`: `checks/pins.py`, `checks/quotes.py`; in `E4`: `checks/edition3.py` | exit 0, a second each | yes |
| A | in `reference/lean/E3-shelf`: `checks/check.py --fresh` | `kernel again: 69 files passed` | yes |
| B | in `E4-shelf` the same | `kernel again: 165 files passed`; 162 without p, 134 without s, 131 without both | yes |
| C | after `lake build` there: `checks/check.py --faults`, in both; start them apart | 85 of 85 in `E3-shelf`, 90 of 90 in `E4-shelf` (85 seen by third-reader, the five new ones here; the 90 together NOT RUN); fewer in `E4-shelf` if the shelf lacks its programs `as they should be` | yes |
| D | in `reference/lean/E3` and `E4`: `checks/build.py --fresh`, then `checks/faults.py build`; **in `E3` also `checks/fingerprints.py`** | `kernel again: 36 files passed`, in `E4` 49; all noticed; `148 theorems, 0 moved or new` | yes |
| E | `examples/run.py all --evaluator EV` | 52 `MATCH`; 50 with one of k and l, 48 with neither, 30 without b | yes |
| F | `compiler/m2/development/layout_writer_test.py`, then with `--faults` | `0 wrong`; `20 of 20` | yes |
| G | `compiler/m2/development/a4_real.py NEW_FOLDER EV` | `PASS 12 runs of 12 due` | no, needs gcc on Linux |
| H | `compiler/linux_compile_test.py EV` | `All passed.` If clang refuses with `-Wgcc-install-dir-libstdcxx`, two versions of gcc are installed: put a `clang` of version 18 first in PATH | no |
| I | `docs/start/check_pages.py` | `… as printed, 0 not`: 554 with all, 291 with none | no |
| P | with p: `docs/start/signed_check.py 1000` | `… as Python says, 0 not` | not tried |
| J | with i: RUN.md's `build` into `../loom-linux`, then `docs/start/prove/check_page.py` | `as they say` | no |
| K | with n: `node playground/test/edition4.mjs`; `node playground/test/compare.mjs --reference EV` | `all as worked out by hand`; nine parts, `0 differ` in each | yes |

The least before a push: 0, A, B, D's build, E, F and K on the PC, G to J and P on any Linux.

**A difference**

| It says | Do |
|---|---|
| `isn't the file that was delivered` | git or an editor changed line ends. Take the folder anew from `git archive` or as a ZIP |
| `before NN: FILE isn't the file that the patch was made for` | look at `git log -- FILE`. If only words changed, that patch has to be fitted and its tests run again. **If a price or an operation changed, stop everything**: prices stand in proofs, answers and pages |
| `these files aren't those that …` | the series is in and right. The script names each page that differs and the owner's patches that touch it. Those have to be fitted |
| 0 fails after the freeze | the freeze changed the edition's page. Read what changed, then write its digest into `reference/lean/E4/checks/pins.json` |
| `came out differently` | never expected: keep the clone, report it |
| a `fingerprint` moved | read the statement. Never write the list anew to make it quiet |

**If the owner says no**

| To | Then |
|---|---|
| a, two editions | n, o and p fall away. README.md goes on calling edition 3 the newest, which is false from the day of the freeze. Take a whenever b, f or g goes in |
| b, five programs | c, f, h, k, l, m, s and t fall away. The proofs stay. The shelf's page keeps "none is proved", which is out of date |
| k or l, a new program | the other can still go in: the lists fit each case. Its proof stays, and the check says that the shelf lacks it. Without k, s falls away |
| n, the browser | o falls away. The page goes on refusing edition 4, and says so |
| g, compiling | u falls away. The script stays |
| i, what a proof is | q and v fall away. The theorems on names stay, without a page for visitors |
| p or s | the page and its proofs aren't there, and the lists of proofs are shorter |
| c, d, e, f, h, j, m, o, q, r, t, u, v | that page or passage isn't there. Nothing else changes |

**Leave out the end:** `--until N` stops after patch N of the series; then nothing of the owner's can go in. **Back:** nothing is pushed: delete the clone. After a push: `git revert`, the last one first.
