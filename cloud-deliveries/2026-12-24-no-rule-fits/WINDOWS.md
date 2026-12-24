# What must be measured on Windows before this goes in

All of it is NOT RUN. The patch is for the time after the freeze of edition 4 and after its two images are pinned.

1. **`check_pins.py`** before and after. The patch changes no digest in code. Here it stops at `gcc.exe`, with and without the patch.
2. **The kept tests with the pinned compiler:** the 24 that build images ([results/kept-images.txt](results/kept-images.txt)), `a1_unmatched.py` among them, and those without images. First `a1_unmatched.py`, `a4_set.py`, `e3_stops.py`, `a1_rules.py`, `a1_offer.py`, `a1_case.py`, `e3_offer.py`, `plan_runs.py`, `rule_shapes.py`: these the patch touches.
3. **Every image is another one.** `a1.h` goes into the bundle of all editions, so all object digests and receipts change, also for programs without rules. Buy the frozen rows again as the team's rule says: `a1_e2_rows.py`, `a1_e3_rows.py` with `reopen` (both need Windows even to start).
4. **The check of the image** (`check_image.py`, `a1_frames.py` on real assembly): the text of a body is the same, so frames and jumps should be too (INFERENCE). One image with a definition without cover, both modes.
5. **The stack.** Helpers grew: with MinGW 13 at -O2, `a1_project` has 576 bytes in an image of E4, `a1_match` 192, `a1_matched` 144. Compare with the pinned compiler and with the margin of 1 MiB. Then a failure in the 64th open call.
6. **The live record through the real pipe** at such an ending: `done`, no owner left, count of lines and of bytes.
7. **Output that breaks off:** close the pipe during the line of the search and during the projection. Expected: exit 3, a beginning of the record, an account that closes.
8. **The gate** lets no program by rules through ("not supported yet: rules"). A gated launch of such a program needs that first; the same goes for a frozen row that ends in a failure ([PLACES.md](PLACES.md), OPEN).
9. **`a1_unmatched.json` against the pinned evaluator:** `a1_unmatched.py --reference EVALUATOR`, seconds, nothing is built.

RUN here as a small forerunner: all units of six images (E2, E3, E4, both modes) compile with MinGW 13 and its real Windows headers under `-Wall -Wextra -Werror`, without a word. None was started.
