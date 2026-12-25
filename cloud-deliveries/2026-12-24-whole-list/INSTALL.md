# Install

PROPOSED. Nothing is installed. For **Windows PowerShell 5.1**; **on Windows all of it is NOT RUN.** On Linux the script and the tests ran, see [REPORT.md](REPORT.md). This folder takes the place of `one-list` and of the seven later deliveries; don't install any of them beside it, nor what one-list replaced. The steps with digests: [LIST.md](LIST.md).

**Before.** The list is made for main at `e2c7b8b8`. There edition 4 is in, but **its record `compiler/m2/editions/E4/FREEZE.md` isn't**. The owner's part waits for that file; `apply.py` refuses it until then.

- Run each block in one window, in this order. Behind `#` stands what must be seen; if something else is seen, stop.
- Hold the build slot, the run slot and the memory cap as AGENTS.md says.
- Never send the output of Git through `>` or a pipe into a file.

**0. Fetch**

~~~powershell
$BRANCH = 'claude/cloud-2026-12-24-whole-list'
$DIR = 'cloud-deliveries/2026-12-24-whole-list'
$WORK = 'C:\LoomBuild\whole'                                          # a new folder outside the repository, without spaces
$env:PYTHONUTF8 = '1'
New-Item -ItemType Directory $WORK | Out-Null
$REPO = (Get-Location).Path                                           # stand in the root of the repository, on main
git status --porcelain                                                # nothing
git fetch -q origin $BRANCH; $LASTEXITCODE                            # 0
git archive --format=zip -o "$WORK\d.zip" FETCH_HEAD $DIR; $LASTEXITCODE      # 0
Expand-Archive "$WORK\d.zip" "$WORK\d"
$P = "$WORK\d\cloud-deliveries\2026-12-24-whole-list"
~~~

**1. Rehearse, any day.** Python 3.9 or later and git:

~~~powershell
py -3 -B "$P\apply.py" $REPO "$WORK\r1" --yes all --rehearse; $LASTEXITCODE      # "All in, ...", then 0
~~~

If main is still at `e2c7b8b8`, the trees are those in LIST.md.

**2. After the freeze**, with the owner's answers, here a yes to 1, 3, 4 and 6 but no program 23:

~~~powershell
py -3 -B "$P\apply.py" $REPO "$WORK\after" --yes 1,3,4,6 --not 23; $LASTEXITCODE      # "All in, ...", then 0
~~~

- Without `--yes` only the series goes in. It changes nothing that is to be frozen, so it could go in before the freeze too.
- The second line shows the name and address that the commits carry. **A push makes both public.** If the address is private, stop, set another, and start with a new folder.
- After a `STOP:` nothing is spoilt: the repository is untouched. Rename the new clone and start again.
- `--show 1,3` only names the steps.

**3. Test in the new clone**, `cd "$WORK\after"`. EV is the built evaluator of edition 4.

| | Command, `py -3 -B` before it | Must end with | On Windows |
|---|---|---|---|
| 0 | in `reference\lean\E3` and `E4`: `checks\pins.py`, `checks\quotes.py`; in `E4`: `checks\edition3.py` | exit 0, a second each | yes |
| A | in `reference\lean\E3` and `E4`: `checks\build.py --fresh` | `kernel again: 36 files passed, from nothing`; `65 files passed` | yes |
| B | in `E3-shelf` and `E4-shelf`: `checks\check.py --fresh` | `kernel again: 129 files passed`; `276 files passed` | yes |
| C | after a build there: `checks\check.py --faults WORD` for `product`, `allowance`, ` 23`, ` 24`, ` 25`, `definitions in`, `fraction` | `… as they should be` | yes |
| D | in `reference\lean\E3`: `checks\false.py` | all refused, one honest file passes | yes |
| E | `examples\run.py all --evaluator EV` | 64 `MATCH` with a yes to all, 30 with none | yes |
| F | `compiler\m2\development\a1_once.py --reference EV` | `{"failed": []}` | yes |
| G | the pinned compiler, `compiler\check_pins.py`, the receipts and the 23 kept tests that [once-and-note's page](https://github.com/Gregory-Cross/LoomLang/blob/dced06855e513742e2c4392ef7350dc59cb250b2/cloud-deliveries/2026-12-24-once-and-note/INSTALL.md) lists for `2-format-once` | as there | **only there** |
| H | `compiler\m2\development\layout_writer_test.py`, then with `--faults` | `0 wrong`; `20 of 20` | yes |
| I | with 2: `node playground\test\edition4.mjs`; `alive.mjs`; `compare.mjs --reference EV` | `all as worked out by hand`; `all as it should be`; `0 differ` in each part | yes |
| J | `docs/start/check_pages.py` | `… as printed, 0 not` | no, Linux |
| K | with 5: `docs/start/signed_check.py 1000`, `docs/start/fractions_check.py`; with 6: `docs/start/prove/check_page.py` | `0 not`; `0 not`; `as they say` | no, Linux |
| L | `compiler/linux_compile_test.py EV`, `compiler/m2/development/a4_real.py NEW_FOLDER EV` | `All passed.`; `PASS 12 runs of 12 due`. Needs clang 18: clang 22 refused a file here because of a warning on two versions of gcc | no, Linux |

**What the PC must still run before a push:** 0, A, B, E, F, G, H. The largest is **G**: step 29, `format-once`, gives every image of editions 3 and 4 new bytes and makes all receipts new. If that doesn't fit the day, stop before it with `--until 28`; then nothing of the owner's can go in yet.

**Memory and time.** Side by side, A and B took 20.5 minutes on Linux with four processors, one after the other about 50. Each needs 4 GB free (`E3` and `E4` 2 GB). **Shorter, 13.6 minutes:** `--fresh` builds the same files up to three times, so build once, in the new clone, which holds no compiled file yet:

~~~powershell
cd "$WORK\after\reference\lean\E4-shelf"
$env:LEAN_NUM_THREADS = "4"
lake build Shelf4 LoomE4.Decode Shelf.Pell.ShelfAudit Shelf4.Network.Pins Shelf; $LASTEXITCODE      # 0; 8 minutes and 8 GB on Linux
~~~

Then A and B **without** `--fresh`, in four windows; the longest took 4 minutes. All four at once hold 12 GB; with less memory `E3-shelf` and `E4-shelf` one after the other. It is from nothing just as well, if the clone is new.

**4. Take it over**

~~~powershell
cd $REPO
git fetch -q "$WORK\after" whole-list; $LASTEXITCODE                  # 0
git merge --ff-only FETCH_HEAD; $LASTEXITCODE                         # 0
~~~

**A difference**

| It says | Do |
|---|---|
| `isn't the file that was delivered` | git or an editor changed line ends. Take the folder anew as in block 0 |
| `before NN: FILE isn't the file that the patch was made for` | `git log -- FILE`. If only words changed, that step has to be fitted and its tests run again. **If a price or an operation changed, stop everything**: prices stand in proofs, answers and pages |
| `FILE isn't the file that the marks in pages/ were made for` | the same for a shared page: make the same change in `pages\FILE`, outside the marks or in both versions, and then write the plan anew; whoever fits it runs `checks/choices.py` |
| 0 fails after the freeze | the freeze changed the edition's page. Read what changed, then write its digest into `reference\lean\E4\checks\pins.json` |
| `came out differently` | never expected: keep the clone, report it |
| a `fingerprint` moved | read the statement. Never write the list anew to make it quiet |

**If the owner says no**

| To | Then |
|---|---|
| 1 | nothing of the owner's goes in. README.md goes on calling edition 3 the newest, which is false from the day of the freeze |
| 2 | the page in the browser goes on refusing edition 4, and the pages say so |
| 3 | 4 falls. The shelf keeps its fifteen programs and its old order |
| 4, or one program | those aren't there; the numbers stay free, and the proofs stay. The proofs' check says which programs the shelf lacks |
| 5 to 9 | those pages or passages aren't there. Nothing else changes |

**Leave out the end:** `--until N` stops after step N of the series. **Back:** nothing is pushed: `git reset --keep` to the commit before. After a push: `git revert`, the last one first.
