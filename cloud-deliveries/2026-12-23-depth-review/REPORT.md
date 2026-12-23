# How deep a compiled program may go: the review

**Verdicts**

| Patch | Verdict |
|---|---|
| `1-depth.patch` | **PASS WITH NITS.** The number, the tables and the printer are right. One slow walk is left, see below |
| `2-tests.patch` | **PASS WITH NITS.** It sees 5 of 8 planted faults. [6-tests.patch](patches/6-tests.patch) teaches it the other three |
| `1-depth-after-seven.patch` | **PASS WITH NITS.** The same change; it applies and the kept tests pass. For Windows it needs [3-far-renamed.patch](patches/3-far-renamed.patch) |

**What holds** (SOURCE, details in [NOTES.md](NOTES.md))

- The printer: 2,100 drawn programs, 16,800 runs on each side, no difference.
- The limit: 32 programs, 320 runs, one call below, at and above it. All right, everything given back.
- The stack: beside the counted frames our own code needs about 3,500 bytes. The margin leaves 1,048,576, so it is guessed, but far on the safe side.
- The edition's test set passes as before (421 documents, 13 not run). No file of edition 3 changes.
- The member `far` does stop the Windows build. Renamed in four lines.

**Still open**

1. **For the owner: the number.** The decision of 2026-12-16 says a *fixed* limit, and the author's page for the owner doesn't mention that word. My lean, PROPOSED: compute the number, but never more than 1,000 ([7-one-thousand.patch](patches/7-one-thousand.patch), optional). Then nearly every program stops at the same call on every compiler.
2. **The launcher's 8,000,000 bytes decide before the new number does.** Ordinary programs reach them at 61 to 400 open calls. Until that changes, the greater depth only helps programs that are started directly.
3. **A second slow walk.** With 74 nested lets around the call, one run took 76 s. [4-nesting.patch](patches/4-nesting.patch) makes it 3.1 s with the same bytes. It should go in with the first patch.
4. **One page fault under wine that I can't explain,** in 1 of 18 runs at the limit. The image itself ended with exit 0, and 50 repeats were clean. It has to be tried on the real PC.
5. The edition's test set builds images with 64, so it never judges the images that people get.
6. NOT RUN: the pinned compiler, a real Windows, `check_pins.py`, the reader of the assembly, the launcher, `5-comparer.patch` beyond compiling it, and my comparison of 2,100 programs on the tree with the seven operations. [NOTES.md, part 8](NOTES.md#8-what-the-real-pc-still-has-to-run) has the list for the PC.

**Order of the patches:** the author's 1 and 2, then 3 (only after the seven operations), 4, 5, 6, and 7 if the owner wants it. I applied them in this order to both trees. 4, 5 and 6 are new and have had no reader but me.

I used no subagents. The checks are in [checks/](checks/README.md), what they printed in `results/`.

Lessons: when a square is repaired in one loop, look for the same pattern in the loop inside it; the programs that measured the repair had bodies too small to show the second one (`results/full.txt`).

New ideas: PROPOSED: (1) let the edition's test set build its images in the two real steps, so that it judges what people run (next edition's set); (2) derive the margin from the compiler's call graph and a measured system part, which would about double the depth without touching the link (compiler); (3) raise or replace the launcher's 8,000,000 bytes before going any deeper (launcher).
