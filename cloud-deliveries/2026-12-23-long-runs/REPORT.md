# Long runs of edition 3: evaluator and compiled

**Verdicts** (SOURCE, run here on Linux at commit 4f07c55f, unless marked)

1. **Loops of 300,000 lines run to the end on both sides, with equal records.** All four programs, both observers, at about 30,000 and 300,000 lines: 16 comparisons, byte for byte, up to 1.16 GB each.
2. **The first thing to stop the real program is a tool, not Loom.** The launcher takes 8,000,000 bytes of a record. That is reached after 2,200 to 3,300 lines, a tenth of the loops you expect. The test runner and `run.py` have the same limit; the quickstart's `run` ends at 64 MB, some 20,000 to 26,000 lines.
3. **30,000 lines are 72 to 110 MB of record,** 300,000 are 0.75 to 1.16 GB. A formula gives the size from program and input alone; from 1,000 lines on it is off by 0.6% at most.
4. **The evaluator leaked, and the one-line patch is right and enough.** At 300,000 lines it held 72 to 81 MB, with the patch 9 to 14, and what is left follows the input.
5. **Its time grew faster than the record; with three patches it doesn't, and halves.** 23.6 s → 10.3 s for 297,525 lines. No stored answer changes. The image takes 2.0 s and grows in proportion.
6. **Two loops that call each other in last place are a trap.** Compiled they stop at 64 frames (all pairs of 32 entries), with exit 0. The evaluator runs on.

## Open

- **Raise the launcher's limit, or send long runs through `stream_compare.py`?** That is for you to decide. Raising the byte limit alone isn't enough: the launcher takes bytes one at a time, so its 12 s would end a record of about 125 MB (INFERENCE). My lean: leave the launcher alone and use the stream comparer, whose comparison read 2 × 884 MB in 27 s with constant memory.
- **The patches need new pins.** `tools/repin.py` makes all but the identities of the two Windows images and the digest of `run.py` that follows from them.
- **The stored set has a gap.** An evaluator that reads a wrong slot in tuples of more than 6 entries passes all 434 documents and all 13 suites. Your program will read far into lists. One more document closes it, but the set is frozen.
- NOT RUN: anything on Windows or with the pinned builds, the whole launcher and `stream_compare.py` (only their readers and the comparison ran), `examples/run.py`, `check_pins.py` (it ends as INCOMPLETE here). No independent review of the patches.

## Where to find what

| Task | Answer |
|---|---|
| 1, 2 | [MEASURES.md](MEASURES.md): programs, times, memory, bytes by kind, the formula |
| 3 | [WALLS.md](WALLS.md): nine limits with number, line and message. Three messages mislead: `stack guard`, `CAPPED frame`, and the place named by the bound of 100,000 entries |
| 4 | [patches/](patches/README.md) and the end of MEASURES.md |
| 5 | [KEEP.md](KEEP.md). My lean: compare both sides as streams and keep a note under 4 KB, with a digest for each 10,000 lines. For the first real certificate also keep the packed record; 884 MB pack to 21 |
| 6 | `results/compared.jsonl`: digests, lengths, exits. A changed bit was found with its line and byte |
| 7 | [LOOPS.md](LOOPS.md): ten rules, each with a pair of programs. The largest savings: branch instead of building a pair (35%), narrow numbers (33%), a chain instead of an index (29%) |
| 8 | `test/long_loop_test.py`, about 10 s. PROPOSED place: `compiler/m2/development` |

**The kept test** runs one loop with 1,000 and with 10,000 turns on both sides and allows 1.5 MB more for the evaluator and 0.5 MB for the image. Seen to fail with the leak in (+23.6 MB), and with two leaks planted in the C runtime: a block never freed (+2.6 MB) and a line never freed (+417 MB). It passes with the ledger patch alone. On main as it stands it fails.

**Two things I worked on as assumptions.** "Events" in your sizes I took as lines of the record; of 30,115 lines of program 1, 26,571 are events. And in program 2 the outer loop asks the inner one for its answer, since the version in which they call each other doesn't run compiled.

Lessons: before planning a long run, multiply the lines by 3 KB and compare that with every tool on the way, because the tools give out a hundred times sooner than evaluator and image; and measure a child's memory through a small starter program, since Linux counts the parent's memory from before the exec as the child's.
New ideas: (PROPOSED) reserve room for a possible stop line in place of writing it, about 40% of the evaluator's time; a document for the next test set that reads slot 7 and beyond; a warning when two definitions call each other in last place, since compiled they will meet the 64 frames; the size formula as a check before a run, so that nobody learns of a limit after an hour.
