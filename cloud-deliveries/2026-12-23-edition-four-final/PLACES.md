# Where the series meets the new comparer for long runs

On main at `4f07c55f` that commit isn't there. So this page lists each place where a patch touches one of its files, for the sitting in which the series is fitted. The table was made by `tools/fit.py ... --places` from the patches; the last column was written by a person who read each hunk.

**The list "patches 4, 5 and 9" is too short.** Patch 2 changes `a1_emit.py` in six places, and patch 6 changes one line of `stream_compare_test.py`. Patch 9 touches only the comparer's test and its records. No patch touches `production_profile.py`, and `long_rows.py` is new.

## The sitting

1. `bash tools/refit.sh REPO 4f07c55f64c65d85cfdf6802b48e21183f93eb77 patches NEW_MAIN NEW_FOLDER`. It applies the series on the old main, moves it to the new one, and stops at a conflict. The table says what each side wants there.
2. At its end `fit.py` says `nothing changed but line numbers and context`, or names each line that differs, with its function. Read every line `LOOK`: the same line has other neighbours there.
3. **What no tool sees.** If the new commit *moves* code into `long_rows.py`, or copies it, a patch still changes only the old place. So look by hand, in the fitted tree: `grep -nE '"a3b-pair"|"E3"|E3_SUITES|DEPTH|\b64\b|Names\(' compiler/m2/development/long_rows.py compiler/m2/development/stream_compare.py compiler/m2/machine/production_profile.py`. A comparison with `"a3b-pair"` or `"E3"` alone leaves out a4-pair. A `DEPTH` that was imported by value keeps 64, since patch 5 sets it in `stream_compare.main`. A `Names()` without its argument takes a division for one formation.
4. Tests: `stream_compare_test.py`, the new comparer's own, `p2_runs_test.py`, `p2_e4_test.py`, `p2_gate_test.py`, `choice_shapes.py`, and `tools/older.py` between the new main and the fitted tree.
5. A digest that the new commit pins for one of these files must be made anew after the patch that changes the file. `compiler/check_pins.py` on the PC finds it. The series itself holds no digest of any of these files (searched).

Tried on a main made up for this, with changes in four of the files and two conflicts: fitted in minutes, `nothing changed`, two `LOOK`, the comparer's tests pass. Four planted changes were each noticed: a changed price, a changed byte in a test, a line moved into another function, a word on the page.

## The places

| Patch | File | Lines before it | Function | goes / comes | What it is |
|---|---|---|---|---|---|
| 2 | `a1_emit.py` | 9 | `top of the file` | 1 / 1 | the import takes `LATER` besides, first arm |
| 2 | `a1_emit.py` | 11 | `top of the file` | 1 / 1 | the same, second arm |
| 2 | `a1_emit.py` | 20 | `top of the file` | 1 / 2 | `E3_PROFILES` now has E4's profile too; `E4_PROFILES` is new |
| 2 | `a1_emit.py` | 127 | `start` | 1 / 1 | members of a start: every later edition like E3 |
| 2 | `a1_emit.py` | 129 | `start` | 1 / 1 | the check of the declarations: the same |
| 2 | `a1_emit.py` | 139 | `start` | 1 / 1 | the check of a schedule: the same |
| 4 | `stream_compare.py` | 26, after it | `top of the file` | 0 / 3 | three constants: profiles with analyses, profiles with divisions, the price of a pair |
| 4 | `stream_compare.py` | 201 | `formed` | 1 / 1 | words |
| 4 | `stream_compare.py` | 206 | `Names` | 1 / 1 | words |
| 4 | `stream_compare.py` | 208–209 | `Names` | 2 / 4 | words, and `divisions=False` in the head |
| 4 | `stream_compare.py` | 210, after it | `Names.__init__` | 0 / 19 | remembers `divisions`; the new method `divided`, which holds the three names of a division against its price |
| 4 | `stream_compare.py` | 216 | `Names.take` | 1 / 5 | a paid `divmod` goes to `divided` |
| 4 | `stream_compare.py` | 244 | `Ending.__init__` | 1 / 1 | profile in `ANALYSES`, not `== "a3b-pair"` |
| 4 | `stream_compare.py` | 249 | `Ending.__init__` | 1 / 1 | `Names` learns whether the profile divides |
| 4 | `stream_compare_test.json` | 8 | `top of the file` | 1 / 7 | six more kept records |
| 4 | `stream_compare_test.py` | 92, after it | `faults` | 0 / 25 | planted faults of division and product |
| 4 | `stream_compare_test.py` | 166 | `StreamCompareTests.test_planted_faults` | 1 / 4 | each with its profile |
| 4 | `stream_compare_test.py` | 168 | `StreamCompareTests.test_planted_faults` | 1 / 1 | 40 faults, not the old count |
| 4 | `stream_compare_test.py` | 195 | `StreamCompareTests.test_the_guard_in_place_of_each_paid_event` | 1 / 1 | two more kinds of event |
| 4 | `stream_compare_test.py` | 216 | `StreamCompareTests.test_a_fault_that_both_sides_share` | 1 / 1 | one more shared fault |
| 4 | `p2_runs.py` | 25, after it | `top of the file` | 0 / 3 | the name of E4's table, and `LATER_SUITES` |
| 4 | `p2_runs.py` | 53 | `family` | 1 / 1 | words |
| 4 | `p2_runs.py` | 60–61 | `family` | 2 / 3 | E4 is a later edition |
| 4 | `p2_runs.py` | 63 | `family` | 1 / 1 | returns the right edition |
| 4 | `p2_runs.py` | 67, after it | `untabled` | 0 / 19 | the new function `untabled` |
| 4 | `p2_runs.py` | 69 | `exception` | 1 / 1 | words |
| 4 | `p2_runs.py` | 77 | `exception` | 1 / 1 | condition with `LATER_SUITES` |
| 4 | `p2_runs.py` | 116, after it | `order` | 0 / 4 | no table: the plan is marked |
| 4 | `p2_runs.py` | 120 | `order` | 1 / 0 | the line `start = ...` moves up by that |
| 4 | `p2_runs.py` | 188, after it | `ask` | 0 / 4 | no table: the run is withheld |
| 4 | `p2_runs.py` | 256 | `_entry` | 1 / 1 | words |
| 5 | `stream_compare.py` | 417 | `guard_stop` | 1 / 1 | words |
| 5 | `stream_compare.py` | 844, after it | `main` | 0 / 2 | **`DEPTH` comes from the image's manifest** |
| 5 | `stream_compare_test.py` | 6, after it | `top of the file` | 0 / 1 | import |
| 5 | `stream_compare_test.py` | 8, after it | `top of the file` | 0 / 1 | import |
| 5 | `stream_compare_test.py` | 16, after it | `top of the file` | 0 / 1 | import |
| 5 | `stream_compare_test.py` | 224, after it | `StreamCompareTests.test_a_stack_stop_needs_the_open_calls_of_the_image` | 0 / 35 | two tests of the depth |
| 5 | `a1_emit.py` | 26 | `top of the file` | 1 / 2 | words: `DEPTH` is the least for E3 |
| 5 | `a1_emit.py` | 348 | `emit` | 1 / 1 | `depth` as a parameter |
| 5 | `a1_emit.py` | 361 | `emit` | 1 / 1 | hands `depth` on to `calls.emit` |
| 6 | `stream_compare_test.py` | 278 | `StreamCompareTests.test_whole_comparisons` | 1 / 1 | exit 3 beside exit 2 |
| 9 | `stream_compare_test.json` | 11 | `top of the file` | 1 / 1 | price of a short division |
| 9 | `stream_compare_test.json` | 14 | `top of the file` | 1 / 2 | one more kept record |
| 9 | `stream_compare_test.py` | 227, after it | `StreamCompareTests.test_what_follows_a_guard_inside_three_open_analyses` | 0 / 16 | a guard's stop inside three open analyses |
