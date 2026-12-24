# B. The fingerprints: the reading

**Lean: NOT RUN.** Lean 4.34.0 isn't on this machine, and this session wasn't allowed to download it. What needs Lean is judged by reading only, and marked. Linux, Python 3.

## 4. `Fingerprint.lean` from `main` on, `fingerprints.py`, README

**Can the checked folder still make the program print an old number?** SOURCE, by reading: not through an instance, a notation or an elaborator. The program imports Lean alone, reads the folder with `importModules` and no extensions, so nothing of it runs. It stops at a name that is missing, at what isn't a theorem and at every term that it can't write. A second name that reads like a wanted one can't stand in for it: `toString` puts such names in marks (INFERENCE).

One way is left, INFERENCE, NOT RUN: `lake env` puts the folder's own library in front of Lean's. A module there with the name `Lean`, `Std` or `Init` would be taken for Lean's by the line `import Lean`. It needs a new file at the top of the folder and a new entry in `lakefile.toml`, so a reader sees it in the diff. No accident makes it. To close it, the program could get the folder's path as an argument and be started without `LEAN_PATH`; somebody with Lean must try that.

**Missing, renamed, extra.** SOURCE, run with a stand-in for `lake` ([checks/list_logic.py](checks/list_logic.py), [results/list-logic.txt](results/list-logic.txt)), so the Python half alone:

| Change | Exit |
|---|---|
| a listed theorem is missing, renamed, or a definition now | 1 |
| one more theorem in the audit without a row; a row of an audited theorem gone; a row without its number | 1 |
| statement or definition changes, also two steps down; one more definition underneath | 1, with the theorems and the definitions among which it lies |
| another version of Lean; the build fails; the program stops halfway | 1 |
| **a row is deleted that only the list has** (81 of the 142 of `E3`, none of the 38 of the shelf) | **0** |
| one more theorem that neither audit nor list names | 0, as documented |

The bold one is a nit: the deleted line is in the diff, as a changed number would be.

**What does somebody see who changes a definition on purpose?** `moved:` and the theorem, for each; then the definitions among which the change is; then the count. The README says what to do: read them, say in the commit what the theorems say now, `--write`. Clear. Missing there: after a theorem is removed or renamed on purpose, `--write` stops with "no theorem", and its row must be deleted by hand first.

## 5. With `guard.patch`

They touch two lines of one block in `E3-shelf/README.md`, so neither applies after the other. Nothing else meets. [fingerprints-and-guard.patch](fingerprints-and-guard.patch) has both, on the proofs folder with `words.patch`: the text says forty-one faults, and `check.py` has 41. The tree of `reference/lean` is then `e905590`. Both orders with the README merged by hand give the same files. INFERENCE: the guard moves `loadShelf` from a proof file into the audit; no theorem of the list rests on it, so no number moves. A Lean build of the two together: NOT RUN.

## 6. The old faults of `E3/checks/faults.py`

43 old faults. **5 run and noticed**: the three for the quotations and the two for the pins, which need no Lean ([results/faults-quotes-pins.txt](results/faults-quotes-pins.txt)). For all 45, old and new, the text to replace occurs exactly once, so each can be planted. **38 old ones (23 build, 15 compare), the control and the two new ones: NOT RUN**, they need Lean:

    cd reference/lean/E3; lake build; python3 -B checks/faults.py
