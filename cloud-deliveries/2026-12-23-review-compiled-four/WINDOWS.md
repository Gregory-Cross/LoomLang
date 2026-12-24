# What only Windows with GCC 16.2 can show

All NOT RUN here. `Py` is the function of INSTALL.md; the build and run slots belong to each.

| # | Question | Command or test |
|---|---|---|
| 1 | Do `a4_nat.c`, `a4_event.h` and the drivers compile without a warning? The flags have `-Werror` | `Py compiler/m2/development/a4_compared.py NEW`, `Py compiler/m2/development/a1_hand.py NEW`: `"failed": 0` |
| 2 | Is each `group_N` a frame below 4,000 bytes, with no loop and no call of `memset` for `pass[...]` with 7, 11 and more places? | two-step build with `a1_bundle.py`, then `check_image.py PLAN PLAN_SHA256 WORK RECEIPT`, for `widens` and `wide` of `a1_hand.json`, both modes |
| 3 | Is the site's number in `r8` where the check of the image looks for it, at every level? | the texts at the end of `a1_hand.py`. Here they ran with `-mabi=ms` |
| 4 | Is D the same in both modes, and does B with D frames fit the reserve in the header? | the manifests of `at-the-limit` and of a recursive start of edition 3; `planned_reserve` in `check_image.py` |
| 5 | Does a run with D frames touch every guard page in turn? | the launcher, one call below, at and above D, 20 times each. Here a stack of 2 MB carried D frames, and the runtime needed 10 KB below the last one |
| 6 | Do 300,000 turns of a call that is handed over take as much memory as 3,000? | the launcher on `pass-on` with those inputs, peak working set |
| 7 | Do E1 and E2 keep their assembly, and does E3 change only in `m1_runtime`, `m1_records`, the offsets in `program` and D? | `Py P/tools/older.py MAIN . NEW` and, for each unit, a comparison of the text of `gcc -S` in both trees |
| 8 | Is the line `loom limit: ...` on standard error read by the judges with CR LF, and does a printed number go through `%llu`? | `Py compiler/m2/development/a4_ends.py NEW`; one run of `starts/hold-long.json` with `after` changed to `commit`: exit 3 and `loom limit: record bytes at d.n visit 1` |
| 9 | Does a lack of storage end with 3 there too? | one a4-pair division of two long numbers under a small memory cap (the PC's `run_capped.py`, not public): exit 3, `digit buffer` or `memory guard` |
| 10 | Is a pipe that closes early told as `record transport`, exit 3? | one a4-pair start whose reader closes the pipe after some bytes; the kept tests have this only as a planted fault |
| 11 | Does the whole `plan_runs.py` pass with the PC's Python 3.14, after `fix/3-seen.patch`? The programs are drawn, so the count could depend on Python | `Py compiler/m2/development/plan_runs.py`: `plan runs: pass`. Here with 3.13; the drawn counts are equal on 3.11, 3.12 and 3.13 |
| 12 | The pins of the images and sources | `Py compiler/check_pins.py`: 0 |
