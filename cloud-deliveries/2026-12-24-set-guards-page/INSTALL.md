# After the freeze: the kept test

PROPOSED. `e4-gaps.patch` adds two files, `compiler/m2/development/e4_gaps.py` and `e4_gaps.json`. It touches no other file, so nothing of the edition's folder, no digest and no pin. Made for e2c7b8b8788e181c22b5c64bac4867cfd2c03094.

```sh
git apply --check e4-gaps.patch
git apply e4-gaps.patch
python -B compiler/m2/development/e4_gaps.py --cmd "EVALUATOR {key} {observer} program-stdin {bytes}"
python -B compiler/m2/development/e4_gaps.py NEW_FOLDER        # compiled programs; NEW_FOLDER outside the repository
```

| Run | Due |
|---|---|
| with `--cmd` | `"starts": 120, "runs": 240, ... "failed": []`, exit 0 |
| with a folder | `"starts": 120, ... "programs": 480, "twins": 4, "failed": []`, exit 0 |

Both took under 15 seconds on Linux. On Windows with the pinned compiler: NOT RUN. There the words for two starts could differ; they stand in e4_gaps.json under `compiled`: `price-above-128-digits` meets the program's limit "quote capacity" (incomplete, as the page allows), and `unmatched-in-a-subject` has no image, since the compiler doesn't support rules that may not match yet.

`compiler/check_pins.py` ends here with INCOMPLETE, since the pinned gcc isn't there: NOT RUN in effect.
