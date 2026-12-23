# How deep, reviewed: the eight answers

Base d2a6cc4. A *frame* is what one open call keeps on the machine stack. *D* is the limit of open frames, the root's among them, *B* the largest sum of frames over a chain of D, *R* the reserve in the image's header (2 MiB), *M* the margin (1 MiB). SOURCE means read in the text or measured in the named file of `results/`. gcc 13 on Linux, mingw gcc 13 under wine. The pinned compiler and a real Windows: NOT RUN.

## 1. Is the number safe?

[BEFORE.md](BEFORE.md) was committed before I opened a patch. Compared with it:

- SOURCE: **the computation is right.** `deepest` takes the greatest D whose worst chain from the root fits in R - M - 4,000. Only functions that the root reaches count, the root is the first frame, and the check of the image computes B again with the manifest's D. Tickets, argument sets, positions and open subjects all get the same D.
- SOURCE: **not every frame is counted, and the text says so.** Counted: `root`, each `definition_N`, and the fill (as 4,000 bytes). Everything else is in the margin. I measured that rest (`stack.txt`, `stack-windows.txt`):

| Beside the counted frames | Linux | Windows |
|---|---:|---:|
| `main`, `m1_program_run`, `a1_root` | 1,264 to 1,328 | 1,344 to 1,408 |
| the highest helper chain: an event's record, down to the memory call | 1,840 | 2,080 |
| the clean-up, with the words of a fault | 880 | 1,056 |
| measured above the last of all D frames, C library included (`stack-measured.txt`) | 1,512 to 1,720 | NOT RUN |

- SOURCE: the runtime has no recursion: the check refuses a cycle in the compiler's own call graph and found none. The projection of a stopped run is printed after all calls have returned.
- INFERENCE: **the margin is guessed, some 300 times what our own code needs.** That is safe. What the real Windows adds (its C library, `WriteFile`, an exception, guard pages) nobody has measured.
- SOURCE: the frames of the final image are those of the sizing one, and both modes get one D (all 35 programs of `limit.txt`).

## 2. What the 64 kept small

| Bound | Found | State |
|---|---|---|
| Walk along the frames, for each record | grew with the square of the depth | repaired by the author; right |
| **Walk inside one frame, for each record** | grows with the square of the nesting. 74 lets around the call: 76 s at D = 267. At half that depth 20 s, where the evaluator takes 1.4 s | **left in the patch.** [4-nesting.patch](patches/4-nesting.patch): 3.1 s, the same bytes |
| **8,000,000 bytes of a stream** (launcher, `a1_compare.py:1006`) | reached at 61 to 400 open calls by ordinary programs, at 2,089 by the smallest possible one (`bytes.txt`) | **left. It decides before D does** |
| 4,000,000 bytes of a record | ends cleanly, exit 3; 1,799 runs with a smaller bound | left, harmless |
| 12 seconds of the launcher | 2.3 s for 2,838 small frames; over it only with the walk above | fine with patch 4 |
| Search for a free ticket | from the start of the table each time | repaired by the author; right |
| Tables | bounded by the stack itself, since a cell has 24 bytes there: at most 43,524 tickets, 4.9 MB. My suspicion that argument sets grow without a frame was wrong (`nested.py`) | fine |
| Fields | the level and all counters have 64 bits. A ticket's generation has 32 and counts its uses, not the depth | fine |
| Time of the compiler | 3,000 functions that call each other: 4.3 s and 172 MB for one computation | fine |
| `stream_compare.py:351` | accepts a stop at the guard after 64 activations, whatever D is | [5-comparer.patch](patches/5-comparer.patch); compiled only, NOT RUN |

Programs that wait inside an operand or a subject write gigabytes at their computed limit. One of my own runs ran out of memory for that reason, so such programs were tested with a limit given by hand.

## 3. The printer

SOURCE (`same.txt`): 2,100 drawn programs, 16,800 runs on each side, **no byte, word, exit or account differs**. Both profiles of edition 3, both modes, both observers. Endings: before the quote, under the hold, after the commit (2,100 asked for of each), end of work, end of construction, the guard (1,558), the bytes of a record (1,799). 13,142 of these runs also equal the evaluator's answer. For editions 1 and 2 the C compiler sees the same text (`older.txt`, 10 profiles). The comparison has seen planted faults (part 6). With patch 4: 300 programs, 2,400 runs, no difference (`same-nesting.txt`).

## 4. The limit

SOURCE (`limit.txt`): **32 programs on the author's patch, 320 runs, all right**, on a stack of 2 MiB: one call below, at, and one above. Largest frame from 368 to 3,248 bytes, D from 328 to 2,838. Three of them, whose records grow with the depth, had D given by hand (90 or 150). Three more programs with frames up to 3,920 ran with patch 4 only. Above the limit each stream is the evaluator's up to the call, then the line that the repository's own `stop_record` gives with the words `stack guard`, a cut for each open subject, one projection. Nothing is held before the teardown, everything is back after it.

SOURCE (`wine.txt`): 3 programs as Windows images in both modes: 17 of 18 runs right. **Open:** in the other one wine reported a page fault (a read at address 8; from the address of the code, in a library of wine: INFERENCE). The image ended with exit 0. 50 repeats at the same limit were clean, and so were 3,294 control runs of an empty program, so I can't say whose fault it is. The same run belongs on the real PC.

## 5. A number for each program, or one for all?

SOURCE: D differs between builds: 400 on Linux and 398 on Windows for one program, 718 and 710, 2,838 and 2,720. It matters in `stream_compare.py` (patch 5), and on the page for users, which must not promise a place. It doesn't matter for `a1_compare.py`. SOURCE: the edition's test set passes on the patch, but it builds from the sizing bundle, so **it judges images with 64, never the ones that people get**. The owner's decision of 2026-12-16 says a *fixed* provisional limit (DECISIONS.md:893). A number for each program departs from that word, and OWNER.md doesn't say so.

**For a number for each program**
1. It uses the room that is reserved anyway.
2. It follows from measured frames, so nobody has to defend it.
3. 100-digit certificates need 336 open calls: 261 stops them.
4. The manifest names it, and the check of the image computes it again.
5. A stop never counts as agreement, so its place proves nothing either way.

**For one number, 261**
1. A program stops at one place, whatever compiler or system made it.
2. It can stand on a page, in a test and in a frozen answer.
3. It is what the owner decided: fixed, and named in the manifest.
4. The launcher cuts most ordinary streams at 61 to 400 open calls anyway.
5. Far less to prove: a constant in place of a computation.

**My lean, PROPOSED: a third way. Compute the number, but never more than 1,000** ([7-one-thousand.patch](patches/7-one-thousand.patch), optional). A program whose recursive frames average at most about 1,040 bytes then stops at exactly 1,000 on every compiler; the author's largest is 880. 1,000 covers all of the author's 323 runs whose need is known (998). Only programs with larger frames keep a number of their own. The price: certificates beyond some 300 digits stop. Tested: the kept tests, and one program at 999, 1,000 and 1,001 calls.

## 6. Eight planted faults

SOURCE (`plants.txt`). The patch's tests see 5 of 8.

| Fault | Seen by |
|---|---|
| the first callee counts, not the largest | `a1_frames.py` (it breaks off) |
| the computation ends when the root's sum stands still | **nobody** |
| profile a3a-pair keeps 64 | **nobody** |
| the table of open subjects stays at 64 | `a1_deep.py` |
| the tables are made for one frame less | `a1_frames.py` |
| the printer leaves the outermost frame out | **nobody**; my comparison sees it |
| a frame keeps its first link | `a1_deep.py` |
| only the innermost frame's tuples are listed | `a1_deep.py` |

[6-tests.patch](patches/6-tests.patch) adds two rows, one start and three twins. I saw each of the three missed faults fail there. It needs patch 4, since one twin edits its text.

## 7. The member `far`

SOURCE: confirmed. `a1.h` declares it before `<windows.h>` is read, which makes the word empty. `m1_records.c` then has two errors in each mode; the other six units compile. No other name of ours is a macro there. [3-far-renamed.patch](patches/3-far-renamed.patch) calls it `beyond`: four lines in three files. All units compile, and a wide shift right gives the same bytes on Linux and under wine (`far-windows.txt`).

## 8. What the real PC still has to run

The build and run slots are held as always. PLAN, FOLDER and the like are the PC's own.

1. `py -3 -B compiler/check_pins.py`
2. `py -3 -B compiler/m2/development/a1_frames.py NEW_DIR`
3. `py -3 -B compiler/m2/development/a1_deep.py NEW_FOLDER`. It takes the pinned compiler.
4. The two-step build of one recursive start of edition 3, in both modes: `py -3 -B compiler/m2/machine/a1_bundle.py START OUT MODE`, measure the frames, then again with `--frame NAME=BYTES` for each and `--fill-frame BYTES`. The frames must be the same in the final image, and `stack.D` in `manifest.json` the same for both modes.
5. `py -3 -B compiler/m2/machine/check_image.py PLAN PLAN_SHA256 NEW_WORKDIR RECEIPT`: MATCH, with D above 64.
6. That image one call below, at and above its D, 20 times each, with both observers. This settles the page fault under wine. Its stream passes 8,000,000 bytes, so start it directly, or use `stream_compare.py` with a larger `--bytes`; that also tries patch 5.
7. How much stack the real Windows uses above the last frame: the painted entry of `checks/stack.py` in one such image. Below 100,000 bytes the margin is amply enough.
8. After the seven operations and patch 3: compile all seven units of one a4-pair start.
