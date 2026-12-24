# The real order against the page of last-lines-four

SOURCE: built twice as fourteen commits, by hand and from the page ([results/whole.txt](results/whole.txt)).

**Every patch applies unchanged. Each step, name and digest of sections 0 to 5 holds as printed**, though the page was written for all eleven commits of three-installs. Its five folder names don't touch what is different now: the proofs and the pages of the shelf. The pins that D writes on the PC don't stand in the way of patch 1 either: its context ends one line above them.

| Commit | Print | In place of |
|---|---|---|
| main | `8be06e3 1dc8510 beb58f4 bb9c1c3 45e621b` | – |
| C, the shelf (01, 02, 03, 05) | tree `83b67c04b6603b5fa468591e1ad50a55d9e33654` | the five trees of three-installs, step 5: they are those of an older main, with 04 |
| D, the evaluator (06) | tree before the pins `46fdce8ae1e690ff4e0a686bc5b618a5ee02adad` | `6ac6fcc8c55f276d82aa39536ddc0d48d44f7cca` |
| | `... ef6cf1c` | the same |
| E, the proofs (07, 08, 09 to 14) | `reference/lean` `b895186` | the same as in `a/package/INSTALL.md` |
| E, more pins | `reference/lean` `8940013` | – |
| E, Lean | four lines "is that of the theorems", 40 files, 21 of 21 | two lines, 46 files, 8 of 8 |
| 1, steps 1 to 8 | the table of the page | **the same, all forty names** |
| 3, source gate | 2,863, 0 in scope | near 2,800 |
| 5, `Beside.lean` | thirty names of `LoomE3.Pell` as new, exit 0 | not mentioned |
| 6, the run sheet | `reference/lean` `cec79bb`, `docs/start` `58fd292` | – |
| 7 | 14 commits; `Whole HEAD` `CB4685E9A62CA926B4ECC05B1220E870BEB577A226608FB31BAB04F2E2F91858` | 12 commits and four names of three-installs, step 10 |
| DAY, block 10 | nine files, or ten with the row on `L`; `Whole $SEEN` | two, or three |

**False on the old page in this order:** "the eleven commits ... are in already"; the way round `e3-words` (not on main); "root of the repository", since commits C to E need their own clone with name and address.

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
