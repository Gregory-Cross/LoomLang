# Where a long run stops, and by what

SOURCE unless marked: run here on Linux with `tools/walls.py`, `tools/comparers.py` and the project's own scripts (`results/walls.txt`). Lines of source are those of commit 4f07c55f. "Lines" are lines of a record: events and the lines of choices.

**Neither the evaluator nor the image stops by itself in a loop of 300,000 lines. The tools around them stop at about 3,000.**

## In the order in which a loop meets them

| # | At | Who, where | What it says | Is that true? |
|---|---|---|---|---|
| 1 | **8,000,000 bytes of record**: after 2,798 lines of program 1, 3,339 of program 2, 3,020 of program 3, 2,242 of program 4 | Launcher, `compiler/m2/machine/launcher.py:23`. The same number in `editions/E3/tests/run.py:37` and `reference/ocaml/run.py:34` | `CAPPED`, `child stream bytes`, `limit 8000000` | Yes. It doesn't say that `development/stream_compare.py` has no such limit |
| 2 | **64,000,000 bytes**: 20,426 lines of program 1 pass, 23,825 don't | `reference/ocaml/linux-quickstart.py:21` | "ended from outside by signal 25. Its record may have grown past 64 MB. Grant less work, or a smaller input." | Yes, and it helps |
| 3 | 64 MiB, 30 s, a grant above 10,000,000 | `examples/run.py:18`, `:20` | NOT RUN, read only | |
| 4 | **12 s** (launcher), 20 s (test set), 60 s (quickstart) | `launcher.py:24`, `tests/run.py:36` | "child deadline", NOT RUN | If only the byte limit were raised, this would be next: the launcher takes its bytes one at a time, 88 MB in 8.5 s here. About 125 MB fit into 12 s (INFERENCE) |
| 5 | **100,000 entries of the input**, a list of 99,987 passes, 99,988 doesn't | Both sides: `program.ml:1275`, `a1_runtime.c:408` | "the walk of the admitted roots reached its bound of 100000 entries at /pool/one" | Half. See below |
| 6 | 8,000,000 bytes of start | `driver.ml:41`, `a1_emit.py:87` | Evaluator: "a start of more than 8000000 bytes". Compiled side: "CAPPED frame" | The first yes. The second doesn't say what is too large, nor the limit |
| 7 | **64 open calls**, compiled only: all pairs of 32 entries, if the two loops call each other | `a1_runtime.c:1579`, the number in `a1_emit.py:26` | A stop with `"cause":"stack guard"`, **exit 0**, nothing on standard error | No. No stack is short; a fixed number was reached. Exit 0 looks like success, so read the last line |
| 8 | 4,000,000 bytes in one line, compiled only | `a1_records.c:12` | "record bytes" | NOT RUN here. dot/0493 met it with numbers of 13,840 digits. The longest line of the four programs at 30,000 lines had 9,445 bytes |
| 9 | Storage, evaluator only, without the patch | `core.ml:210` | Nothing until the machine is full | About 0.23 KB for each line: 1 GB after some 4 million lines (INFERENCE) |

## Notes

- **On 5.** The bound counts entries *on every path*: one that is used twice counts twice. So the message can come with far fewer than 100,000 entries in the pool. The place it names, `/pool/one`, is only where the count ended; nothing is wrong there. Better words: "the input and the literals reach more than 100000 entries, each counted as often as it is reached". A complete graph given as rows may have 315 points; 316 is refused.
- **The walk before the run** is no obstacle in time: 90,000 entries take the evaluator 0.7 s and the image 0.06 s. Making the C text and the image took 0.9 s.
- **Depth of calls in the evaluator:** no limit met. 400 waiting calls ran, but the longest line then has 120 KB and the record 291 MB.
- **The comparer** `stream_compare.py` stops nowhere if `--bytes` and `--seconds` are large enough. Its comparison read 2 × 884 MB in 27 s with 32 MB of memory, and its memory doesn't grow. Only this part ran; the whole tool needs Windows: NOT RUN.
- **Quadratic steps.** One in the evaluator: `get` with index i passes over i entries (`program.ml:3335`). It is small below 20,000 entries; patch 3 removes it. None found in the image, whose time stays at 6.8 µs a line. In the *record* there is a second one, waiting calls (LOOPS.md).
