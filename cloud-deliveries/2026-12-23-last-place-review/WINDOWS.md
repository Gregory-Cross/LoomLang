# What must be measured on the PC

**All of this is NOT RUN.** In Git Bash, in the root of a tree with the patch, with the slots and the memory cap as always. `N` is a new folder outside the repository, written as `/c/...`. If anything else is seen than what stands here, stop.

```windows
export N=/c/LoomBuild/last-place D=compiler/m2/development && mkdir "$N"
```

| # | Command | Expected |
|---|---|---|
| 1 | `py -3 -B compiler/check_pins.py` | exit 0, as before the patch. On Linux it can't finish |
| 2 | `py -3 -B $D/a1_hand.py "$N/hand"` | exit 0. `"starts": 99, "runs": 396`, `"twins": 22`, `"failed": 0`. Then the counted images and the wrong texts, each refused at -O0 |
| 3 | `py -3 -B $D/a1_jumps.py "$N/jumps"` and `py -3 -B $D/a1_rules.py "$N/rules"` | exit 0, `"failed": 0`. Their tables have new counts of frames, so this shows them with the pinned compiler |
| 4 | `py -3 -B $D/a1_compared.py "$N/compared"` | exit 0. `"starts": 54, "runs": 216, "twins": 19`, `"failed": 0` |
| 5 | `py -3 -B $D/a1_offer.py "$N/offer"` | exit 0. It never ran on Linux |
| 6 | `for t in a1_analysis a1_case a1_order a1_form a1_kinds a1_log a1_frames e3_offer e3_shared e3_stops runtime_finds; do py -3 -B $D/$t.py "$N/$t" > "$N/$t.txt" 2>&1; echo "$t exit $?"; done` | exit 0 for each |
| 7 | `py -3 -B $D/plan_runs.py`, then `call_shapes.py`, `arm_shapes.py`, `rule_shapes.py` | exit 0; the first ends with `plan runs: pass` |
| 8 | On the nine also `a4_set a4_compared a4_ends a1_deep profile_names`, as in 6 | exit 0. `a4_set`: match 1856, `"failed": []` |

**Then by hand, since each needs a plan of the PC:**

| # | What | Expected |
|---|---|---|
| 9 | The two-step build (`a1_bundle.py SOURCE OUT production`, measure, again with `--frame` for each function, the drivers `group_N` too) and `check_image.py PLAN DIGEST WORK RECEIPT`, for the starts `pass-on`, `waits`, `by-rules`, `entry-in-it` and `at-the-limit` of `a1_hand.json`, in both modes | MATCH. Frames the same in both steps. With mingw 13 `pass-on` has root 384, definition_1 480, definition_2 304, group_1 48. Other numbers are no fault, 4,000 or more is |
| 10 | The stack bound `B` in these manifests | with one more way of counting: the largest sum over at most 64 definitions, a driver's frame added to each call that goes through it |
| 11 | Run the five images for both observers, 20 times each | the evaluator's stream each time, exit 0. `at-the-limit` ends with a result, not with "stack guard" |
| 12 | A loop of 300,000 turns with two and with three definitions (`tools/long.py` makes the starts), the stream compared while it runs | the same 10,107,516,277 and 8,363,515,485 bytes as here. The memory of the image stays as at 30,000 turns; here 1.8 MB |
| 13 | A caller near the limit: `tools/edge.py`, `program(m, 16)` with m rising | the first m that the build refuses. With mingw 140, and 154 before the patch. With patch 2 the same as before |
| 14 | One image of edition 1, 2 and 3 without such calls | editions 1 and 2: the same object code. Edition 3: the same `program.c`, other object code in `m1_runtime.c`, `m1_records.c` and `program.c`. With the edition 4 variant: the same everywhere |

**And one question that could make the drivers unnecessary:**

```windows
"$GCC" -std=c11 -O0 -fno-inline cloud-deliveries/2026-12-23-last-place-review/tools/musttail.c -o "$N/musttail.exe" && "$N/musttail.exe"
```

`GCC` is the pinned `gcc.exe`, version 16.2.0 by its path. Expected if it can do it: `grown 0` and exit 0. An error of the compiler means no. Here clang 18 says `grown 0` at -O0, and GCC 13 doesn't know the word.

**Before step 9:** `development/stack_report.py`, line 16, doesn't know the drivers. With `root|definition_\d+|group_\d+|fill` GCC's own report covers them.
