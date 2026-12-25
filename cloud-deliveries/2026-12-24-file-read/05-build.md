# 5. All of it, from nothing

SOURCE. Linux, four processors, 15 GB, Lean 4.34.0 for Linux from its makers' page on GitHub. The tree: main at `24500252`, the 32 steps of the whole list, my four. **The check of proofs of `proof-check` is step 28 of the list**, so it judged everything here.

"From nothing": a new clone without a compiled file, built once with four threads, then the four checks side by side, as the whole list advises.

| | Exit | Time | What the judge says |
|---|---|---|---|
| the build, all four folders | 0, no warning | 521 s | – |
| `E3` | 0 | 108 s | 148 statements, 0 moved; 36 files, 3,115 proofs |
| `E4` | 0 | 158 s | 153, 0 moved; **76 files, 7,903 proofs** (before: 65 and 7,038) |
| `E3-shelf` | 0 | 190 s | 81, 0 moved; 129 files, 6,658 proofs |
| `E4-shelf` | 0 | 461 s | 181, 0 moved; **296 files, 13,546 proofs** (before: 276 and 12,369) |

- Together **16.4 minutes**. Lean's three axioms at most, everywhere.
- **Memory:** 10.9 GB at the peak of the build, with four threads, and 16.6 GB with all four checks at once. These are sums over the programs that count shared pages more than once; the machine has 15 GB and never ran short. One check alone: 2.1 GB for `E4`; the judge of `E4-shelf` was seen at 4.9 GB, so **5 GB free for it, not 4**.
- **Not one old fingerprint of the shelf moved.** For `E4` see [04](04-reader.md).
- What the four patches cost: about a minute of the build. The largest files are `Pell` (76 s with other work beside it), `PrimeRead` (53 s), `Code` (41 s) and `Prime` (27 s). That `pell_any`, `prime_any` and `code_any` now hold for every profile makes the kernel read each program twice.

**With the judge of `judge-read` on top** ([the fitted patch](beside/22-judge-read-fitted.patch)), on the same compiled files: `E4` 153 statements, 0 moved, 83 s; `E4-shelf` 182, one more, 0 moved, 399 s; its `false.py` 29 of 29; its `texts.py` 90 of 90.

**The other checks of `E4`** ([results/E4-checks.txt](results/E4-checks.txt)): 1, 2, 4 to 10 pass, among them the 895 documents of edition 4's own set beside its frozen records, 0 differ.

**Planted faults**

| | |
|---|---|
| `E4`, the nine of the author, on the last form | 9 of 9 ([results/faults-E4.txt](results/faults-E4.txt)) |
| `E4-shelf`, four new ones | 4 of 4. The first form of the fourth didn't build and so said nothing; mended |
| `E4-shelf`, the older ones that my proofs could have made idle, 16 | 14 noticed as before, **two had gone idle**: "what comes back to edition 3 is only that something returned" through patch 34, "the theorem on 03 … speaks of numbers only" through my 36. The faulty copy no longer built, so it said nothing about the pins. Mended in 35 and 36: both noticed again ([results/faults-E4-shelf.txt](results/faults-E4-shelf.txt)) |
| mine | 6 of 6 ([06](06-faults.md)) |

**NOT RUN:** Windows and macOS; the other faults of the four folders, some 270, on this tree (they passed on the whole list; none of their files is touched by my patches but `E4-shelf/checks/check.py`); `check.py --fresh` as one command; the steps 33 to 35 each alone from nothing; `E4-text` with patch 22 of the first delivery.
The run from nothing was on the whole list at `f655847d`. Its last commit and my own last mends differ from that tree in one file, `E4-shelf/checks/check.py`, and there only in the list of planted faults (compared file by file).
