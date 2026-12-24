# Where the bare time goes

**For the owner: [OWNER.md](OWNER.md).** Everything is PROPOSED. SOURCE: measured here on Linux, unless marked in the pages. The machine is shared and unsteady: don't trust a single time by less than 15 per cent.

## Verdicts

1. **Without its record a run spends 33 % on arithmetic, 23 % on carrying out payments, 21 % on owners of values, 8 % on asking what is left** (mean of twelve runs). Prices themselves take 1 %, memory 2 %. My guess was right for payments and owners, wrong for arithmetic (7), memory (9) and prices (8).
2. **What buys nothing:** the width of a sum found digit by digit, the allowance read again from its text at each question, empty structures cleared again. Without these a run takes 0.65 to 0.7 of today's time in the middle, 0.23 to 1.0 at the ends.
3. **The compiler option matters more than any patch.** We compile with `-O0`. `-O2` alone gives 0.25 to 0.55. For a note, which is no evidence, the runtime can have it at once (patch 5): with all patches 0.42.
4. **With the record on the four patches bring nothing.** There `short-run`'s "each line once" gives 0.64, `-O2` 0.57, all together 0.33.
5. **Exact prices aren't the wall.** Program 20 by hand, with the same payments and the same stops, is 280 to 390 times faster than ours, about 150 times with the patches. The rest needs a compiler that writes other text.
6. **The proof about C texts needs no change:** the texts are the same in 2,162 cases. The trials of its suppositions about the runtime must be run again.
7. **My advice:** patches 1, 2, 4 and 5 if the owner wants notes, after the freeze of edition 4. Leave out patch 3. Don't change the option for programs with a record now.

## The patches

Time without a record as a share of today's, middle of the programs. Compared: 1,620 runs with the record for each patch and for all together, plus 524 of edition 3's set and 2,144 notes for all together: **none different**. One planted fault in each of three patches was seen.

| | gcc | clang |
|---|---:|---:|
| 1 numbers by words | 0.95; 0.33 to 0.83 where numbers are long | 0.92; 0.37 to 0.87 |
| 2 no needless clearing | 0.89 | 0.96 |
| 3 counts (not worth it) | 0.94 | 0.99 |
| 4 the allowance read once | 0.87 | 0.92 |
| 1 to 4 | 0.71; 0.65 in a quieter row | 0.71 |
| 1 to 5 | 0.43 | NOT RUN |

## Still open

1. **The owner's yes or no to notes** (`short-run`). Without it only patch 1's use for edition 4 is left, and that isn't felt.
2. **The trials of the proof's 25 suppositions**, on the changed runtime and at `-O2`: NOT RUN.
3. **Windows and the pinned compiler, `check_pins.py`:** NOT RUN. Every compiled program gets a new fingerprint.
4. **The frozen sets hardly reach the edges of words:** a wrong carry showed in 6 of 1,536 runs. [nat.c](checks/nat.c) should become a kept test.
5. **A small flaw in `short-run`'s patch 1**: a variable without a value is handed to the note when a run ends early. Harmless today; patch 5 mends it, and the mend is wanted anyway.
6. Program 13 can't run for longer than about a second, since an input may have 100,000 entries at most; 13-a and 13-b lie at 0.8 to 1.2 s. The profile saw only these six programs.
7. The branch `dot/0659-where-the-bare-time-goes` has the same task. I opened it after my guess was pushed: it measured nothing itself.

## Where things are

| Task | File |
|---|---|
| 1 the guess, pushed first | [01-guess.md](01-guess.md) |
| 2, 3 programs, start, table | [02-time.md](02-time.md) |
| 4, 5, 6 changes, times, with the record, the proof, the second reader | [03-changes.md](03-changes.md), [patches](patches), [results](results) |
| 7 what to leave alone | [04-leave.md](04-leave.md) |
| 8 the wall | [05-wall.md](05-wall.md), [graph.c](wall/graph.c) |
| 9 the owner's page, changed after one reader | [OWNER.md](OWNER.md) |

The tools need a scratch folder in the variable `S`: the tree `note` (base, ten patches, `short-run`'s patch 1), a tree for each patch, `shelf` (with the five newer programs) and the evaluator in `ev`. Subagents: one second reader of the patches, one reader of the owner's page.

Lessons: look at the machine code before blaming the C text, since `={0}` at `-O0` was a tenth of some runs; and a patch can silently blind a kept test whose planted fault looks for the old line, so search the tests for lost texts (checks/anchors.py).
New ideas: PROPOSED · run `anchors.py` before every change of the runtime (compiler/m2/development) · compile notes with `-O2` also as a check, since it found an unset variable that `-O0` hid (compiler/run-note.py) · hand-written twins with the same payments as a second judge of prices, 60 of 60 stops alike (wall/graph.c; SkeinLab, tests of prices) · let the compiler prove that a number stays below 2^64 and keep it in a variable: the only road to the wall (optimizer, text theorem)
