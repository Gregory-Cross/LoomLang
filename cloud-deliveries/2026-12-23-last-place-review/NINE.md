# On top of the nine patches of edition 4

SOURCE: run here on Linux with gcc 13 and OCaml 4.14.1. The nine give the trees that INSTALL.md names, up to `5840335`.

| Patch | On the nine |
|---|---|
| `1-last-place.patch` (for main) | does **not** apply: five files refuse |
| `1-last-place-on-seven.patch` | **fits as it is.** One file moves by five lines, nothing else |
| [`patches/1-last-place-on-nine.patch`](patches/1-last-place-on-nine.patch) | the same change with the right places, for an exact `git apply --index` |
| [`patches/1-last-place-edition-4-only-on-nine.patch`](patches/1-last-place-edition-4-only-on-nine.patch) | mine. Only a4-pair hands calls over |

Use one of the last two, never both. The sentence for the page is a patch of its own, `patches/3-sentence-for-edition-4.patch`, and goes on the nine too.

## The change for both editions, on the nine

| Tested | Result |
|---|---|
| The set of edition 3, compiled | 421 of 434 ran under both observers, 0 differ, 13 not run, as without the change |
| The set of edition 4, compiled (`a4_set`) | match 1856, reported 76, refused 252, no image 12, incomplete 12, failed none. These are the numbers in INSTALL.md |
| The repository's tests, 49 runs of tests ([results/tests-on-nine.txt](results/tests-on-nine.txt)) | exit 0 but for five, which the next two rows explain |
| `a1_jumps`, `a1_rules` and their twins | on Linux their last part needs mingw's GCC. With it: 42 and 69 twins, 0 failed |
| `test_a1_import` | exit 1 with the change and without |
| `a1_hand` | 99 starts, 22 twins, 0 failed |
| Drawn programs, edition 3 | 600: 1,198 runs equal, 2 meet a limit of the printing (seed 114, also on main without the change) |
| Drawn programs under a4-pair, with the seven operations | 600: 1,200 runs equal |
| The same with room for 300 frames | 100 programs, 200 runs equal. Calls that wait 200 deep: equal |
| Loops of 6,000 turns under a4-pair | two, equal, 1.8 MB |

## For edition 4 only

What it changes against the patch above, 11 files:

1. `calls.py`: `last` is true for a4-pair alone, and the checks of the text ask for the drivers, not for the edition.
2. `a1_bundle.py`: `handing` asks for a4-pair.
3. The runtime: what is new stands under `LOOM_A4` in place of `LOOM_A3`.
4. The three stored tables of edition 3 keep the bytes that they had. `plan_runs.py` hands over for E4 alone.
5. The 99 kept starts stand under a4-pair, with the evaluator's streams made anew.

| Tested | Result |
|---|---|
| **Edition 3 untouched** | 1,152 starts: the same C text and the same manifest for all. The runtime's assembly is the same in all 28 comparisons (gcc and mingw, -O0 and -O2) |
| `a1_hand`, `plan_runs`, `a1_compared`, the three tests of shapes | exit 0 |
| Drawn programs under a4-pair | 300: 600 runs equal |
| Drawn programs of edition 3 | 300: 548 runs equal, 52 stop at 64 frames, as they do today |
| Stops at every boundary, 4 programs | 2,072 runs equal |
| Memory refused, 10 programs | 589 runs, all exit 3 and clean |
| The repository's tests, the same 49 runs ([results/tests-edition-4-only.txt](results/tests-edition-4-only.txt)) | the same as above: exit 0 but for the same five. With mingw the twins of `a1_jumps` and `a1_rules`: 0 failed. `a4_set`: failed none |
| The set of edition 3, compiled | 421 ran, 0 differ, 13 not run |

`patches/2-room-in-driver.patch` goes on the first variant. For the second there is `patches/2-room-in-driver-edition-4-only.patch`: 100 drawn programs under a4-pair equal, and the image check takes 40 of them. Nothing else was run on it.
