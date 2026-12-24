# Calls in last place, for edition 4 only: the second reader

| Patch of the earlier reader | Verdict |
|---|---|
| `1-last-place-edition-4-only-on-nine` | **RETURN** alone. **PASS WITH NITS** under my patches 2 and 3 |
| `2-room-in-driver`, both forms | **RETURN**, mended |
| `3-sentence-for-edition-4` | **RETURN**, mended |
| `4-room-check` | **PASS**, but not taken |
| `5-kept-tests` | **RETURN** for edition 4 only, mended |
| **Patch 4 or 2?** | **Patch 2, as mended** |
| **Edition 3** | **stays as it is, byte for byte**, but for the digests of the compiler's own sources |
| **The series** | six patches, complete on Linux. **Windows: NOT RUN** |

**The main finding.** With GCC 16.2.0, patch 1 with 4 and patch 1 with 2 both make images that the check of the image refuses, as soon as a call of a group has 7 arguments. With patch 2 that hit 55 of 100 drawn programs. All earlier runs used GCC 13, which doesn't show it. I used a public GCC 16.2.0 for Windows targets. It isn't the pinned build, but it clears arrays just as `calls.py` says of the pinned one. My patch 2 mends it: 200 of 200 drawn programs taken, and every width I tried from 1 to 100.

## Still open

1. **The owner's yes to the sentence on edition 4's page** (patch 5).
2. **A reader for my patches 2 to 6.** What is new in each: end of [REVIEW.md](REVIEW.md).
3. **The PC**, first `a1_hand.py`, then part 4 of [INSTALL.md](INSTALL.md).
4. Three half sentences of the page's row came after the last blind reader ([READERS.md](READERS.md)).
5. Whether edition 3 may have the change stays the owner's question. Nothing here touches it.

Statements are SOURCE (run or read here, Linux, gcc 13, OCaml 4.14.1), unless marked.

## The nine parts

| Part | Result |
|---|---|
| 1. The patches | [REVIEW.md](REVIEW.md) |
| 2. Edition 3 | 26 starts of the shelf, 434 of its test set and 1,410 from the repository's tables, against the nine patches without the change: the same C text, frames, stack bound and refusals. All 289 images of shelf and set that can be built, linked with GCC 16.2, have the same bytes. 672 objects of the runtime, all older profiles, are the same |
| 3. The sentence | six blind readers. The old one had more than one reading, and "no record shows" isn't true of a stop at the limit on open calls. Mended. 'May' stays |
| 4. The manifest | names each call that is handed over (`hands`), for a4-pair only. The image check compares the list with the program. In 300 programs it agrees with my own count from the page's words, 2,658 calls |
| 5. Faults | the five, each planted at least twice, and 14 of mine in the moves: a kept test notices every one ([FAULTS.md](FAULTS.md)). One second way got past the old patch 5, so I added a row |
| 6. Drawn programs | 3,010 drawn, 1 not judged since the evaluator needed over 60 s. **15,043 of 15,046 runs equal**, at the price and one below too. The other 3 are one program whose answer is too long for the image to print; it says so and ends with exit 3 |
| Stops from outside | 30 programs, each event at three boundaries: 13,098 runs equal |
| Memory refused | 30 programs, each request refused once alone and once with all after it: 69,392 runs, all exit 3, all given back |
| 7. 300,000 turns | the table below |
| 8. The shelf | `14-divisible-by-three`, three states that call each other. 24 numbers of up to 200 digits: right and equal. Without the change 6 of these runs stop at the limit |
| 9. The series | [patches/](patches), [INSTALL.md](INSTALL.md) for PowerShell 5.1 |

**What changes for edition 3 and why it can't show:** the text of three runtime files and of the compiler, so the member `sources` of each manifest. The new lines stand under `LOOM_A4`, which older editions don't set, and the machine code is the same. Receipts that bind those sources are to be made anew. `examples/run.py` can now name a profile; the starts of programs 1 to 13 stay the same.

**Memory at 300,000 turns.** The whole stream is the evaluator's, byte for byte.

| Loop | Stream | Compiled, 3,000 turns | Compiled, 300,000 | Evaluator, 300,000 |
|---|---|---|---|---|
| two definitions | 13.1 GB | 1.8 MB | 1.8 MB | 3.0 GB |
| five definitions | 13.3 GB | 1.8 MB | 1.8 MB | 3.1 GB |
| three states reading a long tuple | 17.2 GB | 1.9 MB | 3.4 MB | 2.1 GB |

The 3.4 MB are the tuple of 50,000 letters. At 50,000 turns it is the same number. A tuple of 300,000 can't be given, since a start may have 100,000 entries; the machine reads its word six times.

## The series on the three states of edition 4

| On top of | Fits | Tested |
|---|---|---|
| the nine of `edition-four` | yes, with `5-page` | all of the parts above but the kept tests |
| the fourteen of `edition-four-final` | yes, with `5-page-on-fourteen` | 48 runs of kept tests ([results/kept-tests.txt](results/kept-tests.txt)): exit 0, but for five. Four need a compiler for Windows in their last part; with GCC 16.2 that part ends with 0. `test_a1_import` needs a Windows module |
| the seventeen of `edition-four-reader`, on main `841eb91f`. They appeared while I worked | yes, with `5-page-on-fourteen` | the kept tests of this change, `a4_set`, the gate's tests, 120 drawn programs |

Main has moved on to `875e89ad`. It touches no file of this series.

## NOT RUN

- Windows, PowerShell 5.1, the pinned compiler, `check_pins.py`, a linked image under Windows, the whole reader of the image. I put the assembly text through `checked_sites`, not whole images through `check_image.py`.
- The drawn programs in the development build, but for those in `a1_hand.py`.
- 300,000 turns with the observer `linked-exact`.
- The speed of a waiting call with one copy more.

**Subagents:** six blind readers of the sentence. The rest filled the four cores, so I did it one after another.

Lessons: before a cloud run stands in for the PC, look for the same version of the PC's compiler; conda-forge has GCC 16.2.0 for Windows targets, and ten minutes with it showed what thousands of runs with GCC 13 couldn't.
New ideas: (PROPOSED) (1) GCC 16.2.0 does `musttail` at -O0, for Linux in a run and for Windows as a plain `jmp` in the assembly text: the drivers could go, if the image check learns a jump to another definition and somebody finds a place for the arguments (compiler, later); (2) run `image16.py` on every change of printed C before it goes to the PC (cloud checks); (3) let a fault runner refuse a fault that doesn't compile, since that looks like a notice: one of mine did (check tools); (4) keep one start with a wide call in each table of starts, since GCC treats arrays differently from 7 and from 11 places on (tests).
