# Install

PROPOSED. Nothing is installed. Windows: NOT RUN.

**Order.** The series of `last-reader`, as its INSTALL.md says; then the owner's patches a to j that got a yes; then these four, each with `git apply --index`. 1 and 2 also go on the series alone.

| Patch | Needs | What it changes | Sees a visitor something? |
|---|---|---|---|
| [1-linux-compile](patches/1-linux-compile.patch) | the series | `compiler/linux-compile.py`, its test, a header of ten lines | no |
| [2-names](patches/2-names.patch) | the series | `Renamed.lean` in E3, one line in E4, two examples in `E3-shelf/checks/Carried.lean` and four lines in its `check.py`, the lists and audits of the three folders | no page for visitors |
| [3-owner-compile-page](patches/3-owner-compile-page.patch) | 1 and the owner's **g** | `docs/start/COMPILE.md` | yes |
| [4-owner-prove-page](patches/4-owner-prove-page.patch) | 2 and the owner's **i** | `docs/start/PROVE.md`, a second word for `prepare.py`, `again.json`, `AgainProof.lean`, their check | yes |

**The owner's question for each that visitors see**

- **3:** May the page on compiling say that six versions of gcc and clang were tried on 843 programs of the test set without a different answer, and that this speaks of these programs alone?
- **4:** May the page on proving a program show that a proof still holds after a change of names or a new definition, with an example of a few lines?

**Test after it**

| Command | Must end with |
|---|---|
| `python3 -B compiler/linux_compile_test.py EVALUATOR` (Linux) | `All passed.` |
| in `reference/lean/E3` and `E4`: `checks/pins.py`, `quotes.py`, `build.py --fresh`; in `E4` also `edition3.py` | exit 0; `kernel again: 36 files passed`, in `E4` 49 |
| in `E3-shelf`, `E4-shelf`: `checks/check.py --fresh` | `kernel again: 69 files passed`, and before it `theorems carried over to changed programs: passed`; in `E4-shelf` 120 |
| the tree with a to j and these four, on the stand-in for the freeze | `d18302fe9183ffff968a29a4e9ee3919c86ca569` |
| with 3 and 4 (Linux): `docs/start/check_pages.py`, `docs/start/prove/check_page.py` | `455 as printed, 0 not` with all of a to j; `as they say` |

If `edition3.py` in E4 names other files: another patch changed E3 too. Read what, then `edition3.py --write`. The same for the lists `statements.txt`, `beside.txt` and `fingerprints.txt`: here they only grew.
