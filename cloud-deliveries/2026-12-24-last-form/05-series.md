# 5 to 7. The joined series, its checks, and the day after

SOURCE, run here on Linux (GCC 13, OCaml 4.14.1, Lean 4.34.0), unless marked.

## The series on the new main

**All nine patches apply to `9100b7f1` byte for byte**, without a shifted place, and with the tenth the tree is `a3dc497f284ea12bafb930d61bc1cd30a08f6425`. The new main changed only `README.md` and Lean files, and none of the five folder names in INSTALL's table. So no number, name or digest of `two-reasons`' page for `guard-exit` changes through main.

| | guard-exit, eight | with patch 9 | with patch 10, **this form** | with the page's mends |
|---|---|---|---|---|
| patches, commits | 8 | 9 | **10** | 11 |
| documents, small set, keys | 843, 457, 1002 | 895, 509, 1054 | the same | the same |
| runs of the set | 1,686 | 1,790 | the same | the same |
| `a4_set`: match, incomplete, refused, no image, only reported | 2492, 12, 730, 12, 126 | 2688, 12, 730, 24, 126 | the same | the same |
| `e3_gaps --evaluator`: cases | 470 | 474 | the same | the same |
| `a4_ends`: starts, runs, twins | 17, 80, 9 | 17, 80, 9 | **17, 90, 11** | the same |
| `editions` | `7953676` | `ee146c2` | the same | `b698d87` |
| `machine`, `runtime`, `integration`, `src` | `a2db4bd` `e91b943` `d90c98a` `69f7669` | the same | the same | the same |
| page, SHA-256 | `c6b16117…` | the same | the same | `fddf9d7d…` |

The pages are [INSTALL.md](INSTALL.md), [DAY.md](DAY.md) and [FREEZE.md](FREEZE.md), everything they need is in this folder, and [PAGE-FORM.md](PAGE-FORM.md) is the difference for the other form. They were made by [checks/pages.py](checks/pages.py), in which each change is an old and a new text. FREEZE.md is that of `guard-exit`: it had the new exit already. New in DAY.md: the decision on the exit needs a row in the register too, since its record isn't public.

## What the pages name and Linux can do

| What | Result |
|---|---|
| the large set, plain and renamed | 1,790 of 1,790, twice |
| edition 3's set, plain and renamed | PASS; PASS, renamed |
| the 13 suites, regular evaluator | 936 runs, all PASS |
| `a4_ends`, `a4_storage`, `e3_gaps`, `a4_texts` against the evaluator; `a4_limit` | all without a failure |
| the two long starts, evaluator alone | exits, bytes and digests as in INSTALL 4 (by [checks/long.py](checks/long.py), since `long_rows.py` needs Windows) |
| 23 kept tests with images (four of "the first five", the nineteen) | 23 of 23 exit 0 ([images](results/images.txt)), with the tenth patch `a4_ends` again |
| `older.py`, main against this form | as expected, 12 profiles, both modes |
| Lean: E3 `quotes`, `pins`, `build`, `compare` | all exit 0 |
| Lean: E3-shelf `check.py` | exit 0, 46 files |
| Lean: E4, the seven checks, `Statements`, `Beside` | all exit 0; 740 statements, 895 documents ([lean](results/lean.txt)) |
| INSTALL 0 and 1 from the page, PowerShell 7.4.6, arguments as in 5.1, `core.autocrlf=true` | `10 OK`, ten times `committed`, each name as in the table, tree as above; then patch 11 with [PAGE-FORM.md](PAGE-FORM.md) ([rehearsal](results/rehearsal.txt)) |

These ran once, on the form without the page's mends. With the mends I ran what reads the page: the set's own check, `a4_page`, `a4_descriptor`, `broken_off_test`, `quotes`, `pins`. The other results carry over by INFERENCE, since no other file differs.

NOT RUN on Linux: the planted faults of the three Lean folders (`faults.py`, `check.py --faults`), which the pages don't name; blocks 8 to 16 of DAY.md.

## What is left for Windows, exactly

1. **PowerShell 5.1** itself, for every block of the three pages.
2. INSTALL 0: `check_pins.py`, the old probe build, `test_a1_import.py`. On Linux `check_pins.py` stops before it says anything.
3. INSTALL 2: the four builds of the evaluator with the pinned OCaml, and `pin.py`. The two image digests can only come from there.
4. INSTALL 3 with those images: the set four times, edition 3's set four times (with `--probe` never run here), the 26 suite runs, **the source gate and its number, which the owner must accept**.
5. INSTALL 4 with the pinned compiler: the five first tests (`a1_hand` matters most), the nineteen, `older.py`, `gate_trial.py stand-in`, the two long rows by `long_rows.py`.
6. The six rows with a plan, and the seven starts of the calls in last place: the launcher, `check_image.py`, frames and depth of the real stack. **The new exit 3 has been seen only without the launcher.**
7. INSTALL 5 on Windows: the same Lean text, so it repeats what passed here.

## The series for the day after the freeze

`last-reader` at e59917c9, tried patch by patch on both forms with the freeze played by a stand-in ([results/day-after.txt](results/day-after.txt)). The result is the same on both.

- **Its 16 patches and nine of the owner's ten apply.**
- **`a-two-editions` stops**, at `README.md`, the row "Proofs": main's new sentence on the front page (`9100b7f1`) stands where the patch expects the older one. It isn't this form's doing.
- **`apply.py` itself stops at once**, INFERENCE from its `plan.json`: it names main 8ba9ad83 and the eight patches of `last-lines-four`. Of the patches that it puts in before the freeze, twelve are on main already (`three-proofs-read`, and `words` of `proofs-go`) and must go from the plan; the five of `proofs-joined` still apply.
- `third-reader` had no REPORT.md when I looked last (4577f843), so it isn't judged.
