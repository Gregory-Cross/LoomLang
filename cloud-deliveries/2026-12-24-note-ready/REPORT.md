# A run without its list of steps, ready to go in

| | Verdict |
|---|---|
| **1, the compiler makes such a program** ([1-without-list](patches/1-without-list.patch)) | **GO**, after the whole list, once the PC has run [INSTALL.md](INSTALL.md). Taken as it was; I found no fault in it |
| **2, the command** ([2-run-note](patches/2-run-note.patch)) | **GO on Linux in my mended form**, after somebody else has read the mends. As delivered it had eight faults: a program without a bound on storage, and an exit that says "the note is wrong" when a file is missing, among them |
| **3, the page** ([3-page](patches/3-page.patch)) | **GO with a yes to question 7 of the whole list**; without that its page doesn't exist |

**With the list nothing changes.** All 444 programs of the shelf and of edition 4's small set that compile are the same file as before, byte for byte, and write what is due (886 runs; 2 of them stop at a limit of the build, as before). No byte of an edition changes.

**Every claimed line of every note was due,** for the same starts, by a comparer that shares nothing with the command. **Sixteen planted faults are all seen by the kept test,** and the clean tree passes. One got through my first version, and one led me to a race that left programs running.

**What it saves:** 7.1 s and 136 MB become 0.03 s and 157 bytes for the largest saving of three programs. Compiling takes 0.5 to 0.8 s either way, so short runs gain nothing.

## Still open

1. **Windows, all of it: NOT RUN**, nor PowerShell. The pinned compiler, `check_pins.py`, `test_a1_import.py`, `a1_once`, `a1_offer` and `a4_ends` neither. Receipts that name a unit's text are made anew, best on the same day as step 29 of the whole list.
2. **Nobody but me has read** my mends in `run-note.py`, `run_note_test.py`, `linux-compile.py` and `tools/same_text.py`, or the very last words of the note.
3. **An answer ends with 5, not 0.** Whoever scripts it must know. My own first page said 0; edition 4 keeps 0 for a whole record, so 5 stays.
4. **A program of edition 3 that refuses a start** can't say so apart from a fault of its own. The note says that it doesn't know.
5. "No rule fits" has words, but no program that compiles today can end so: NOT RUN. A disk that fills up just when the note is written: NOT RUN.

## Where things are

| Task | File |
|---|---|
| 1, pushed before I opened the patch | [01-before.md](01-before.md) |
| 2, 3, 4, 5 | [02-review.md](02-review.md) |
| 6, 7 | [03-ends.md](03-ends.md) |
| 8, 9 | [04-measured.md](04-measured.md) |
| 10 | [INSTALL.md](INSTALL.md), [patches](patches), [messages](messages), [tools](tools) |
| scripts and raw results | [checks](checks), [results](results) |

Base: main at `24500252` with the whole list at `e2562bc2`, a yes to every question. That branch moved while I worked; only a Lean patch and its own pages differ, and I put my series on the new state and tested it again there. Patches 1 and 2 also apply to the series alone, without the owner's part; there I ran no tests. Two subagents were used, both as readers of a note.

SOURCE, run or read here on Linux, unless marked. Written 2026-12-25T03:07:33Z.

Lessons: run the clean tree beside the planted ones and read *which* check sees a fault. Twice every fault was "seen" because the copy was broken, and one fault seen by a check that had no business with it was a real race in the command (checks/faults.py, checks/race.py).
New ideas: PROPOSED · one compiled program could take many inputs, since it is bound to its program and literals and not to the input; a `run-note.py many` would save the 0.6 s of compiling for each, which is most of the time for short runs (compiler; read in `a1_emit.prepare`, not tried) · `linux-compile.py` starts its two programs without the tie to its own life; one line would give it (compiler) · a program of edition 3 could say `refused:` as those of edition 4 do (child.c; it would change its images)
