# The real order against the page of last-lines-four

**Main moved while this was made.** On 2026-12-24 the team put the first two commits of the order on main itself: `b8747ba` (the shelf) and `8ba9ad8` (the evaluator, with the two images of the PC). INSTALL.md fits that main and begins with the proofs. The whole order from `c6ef29ca` was rehearsed before that; its page is in the history of this branch at `8f90508`.

SOURCE. **Every patch that is left applies unchanged to the new main. Each step, name and digest of sections 0 to 5 holds as printed**, though the page was written for all eleven commits of three-installs. Its five folder names don't touch what is different: the proofs and the pages of the shelf. The digests that the PC wrote into `run.py` don't stand in the way of patch 1: its context ends one line above them.

What main got differs from the patches of three-installs in six files, none of them under a name of the page: three pages, and three files of the Rust comparison, which got a better mend. (`run.py` and `stream_reference.py` hold the PC's digests besides.)

| Commit | Print | In place of |
|---|---|---|
| main `8ba9ad83` | `8be06e3 1dc8510 beb58f4 bb9c1c3 ef6cf1c` | the same |
| C, the proofs (07, 08, 09 to 14) | `reference/lean` `b895186` | the same as in `a/package/INSTALL.md` |
| C, more pins | `reference/lean` `8940013` | – |
| C, Lean | four lines "is that of the theorems", 40 files, 21 of 21 | two lines, 46 files, 8 of 8 |
| 1, steps 1 to 8 | the table of the page | **the same, all forty names** |
| 3, source gate | 2,863, 0 in scope | near 2,800 |
| 5, `Beside.lean` | thirty names of `LoomE3.Pell` as new, exit 0 | not mentioned |
| 6, the run sheet | `reference/lean` `cec79bb`, `docs/start` `58fd292` | – |
| 7 | 12 commits; `Whole HEAD` `14BA87CD6723A7D53F95E850CCAFDE4FF448604CF59ADE90FF920CDB1BA08BFC` | – |
| DAY, block 10 | nine files, or ten with the row on `L`; `Whole $SEEN` | two, or three |

**False on the old page in this order:** "the eleven commits ... are in already"; the way round `e3-words` (not on main).

**`Whole`** is new: one digest over all files of the commit but `run.py` and `stream_reference.py`, which hold digests of the PC. The five names of the page don't cover `compiler/m2/development`, `docs` or `reference/lean`: a wrong byte there went past them ([results/wrong-byte.txt](results/wrong-byte.txt)).

## The difference between the two series

SOURCE: the tree after the old patch 8 with `mend/` on top is, as a Git tree, the one after the new patch 8: `cfcaef650e6ba3591b70336987a685cfa5207a4c`. It is nine files:

| File | What | Verdict |
|---|---|---|
| `EDITION.md` | the three sentences | right, see REPORT |
| `tests/README.md` | who writes which of the four words; half a sentence at *incomplete* | right: run |
| `tests/SET.tsv` | one column in 82 rows, no other byte | right: 59 stops from outside under "Interruptions" of E4-e, 23 others under E3-b. Both labels were in use in the old rows. All 82 are rows of edition 3's table or stops |
| `tests/SHA256SUMS`, `pins.json` | digests | right: recomputed |
| `run_test.py`, `writer_refusal.py`, `broken_off_test.py`, `a1_frames.py` | test rows | right: six faults of mine are seen, and without a fault all four pass ([results/planted.txt](results/planted.txt)) |

Patches 1, 6 and 8, and all of `tools/` and `long/`, are the same bytes as before. FREEZE.md: one half sentence, "so has every run ...", which is sentence 3. `read/README.md`: the two digests and the new sentences, right.
