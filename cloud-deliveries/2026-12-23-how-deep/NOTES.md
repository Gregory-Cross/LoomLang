# How deep may a compiled program go: the seven answers

Base: 970346088427806ed61e5c1767948a78384a4286. A *frame* is what one open call of a generated function keeps on the machine stack. *D* is the limit of open frames, the root's among them. *R* is the stack that the linker reserves, *M* the margin, *B* the largest sum of frames over a chain of D calls. *Edition 4* means the drafted patches for the seven operations.

SOURCE here is what I read in the repository or measured in a run named beside it. gcc 13 on Linux and mingw gcc 13 for Windows, `-O0` as the repository compiles. The pinned gcc 16.2: NOT RUN.

## 1. Where the 64 comes from, and what depends on it

SOURCE. The owner decided on 2026-12-16 (DECISIONS.md, "Provisional depth limit") that milestone 2 has *a* fixed provisional limit, named in the manifest. The decision names no number. The 64 came with commit 554bea94 of 2026-12-21. I found no derivation. Against the checks that exist it is small: 64 frames of ordinary size take about 26,000 bytes, and the check of the image leaves room for 1,048,576.

| Depends on it | Where | If the number moves |
|---|---|---|
| The guard | `A1_DEPTH`, `runtime/a1_runtime.c:1579` | the stop comes later |
| Tables of tickets, argument sets, producers, open subjects | `calls.py`, `longest`, `storage`, `subjects` | they grow with it, or a run ends with "ticket table" |
| B and the walk to it, `stack.D` | manifest, `a1_bundle.py` | other manifest, other digest of the units |
| Check of the image: B + fill + M is at most R | `check_image.py`, `planned_bound`, `planned_reserve` | must know the new D |
| Frozen streams of edition 1 that stop at 64 | `frozen/A1`: DC3, DC7, CL1s, SJ4, their ledgers and controls | they would be wrong |
| Planted faults of edition 1 that count 64 or 65 live tickets | `A1_O9_LIVE`, `call_twins.py` | the same |
| Tests of edition 3 that stop at 64 | 18 starts of `a1_jumps.json`, `derived/DC-ordinary`, `arm_shapes`, `plan_runs`, `e3_stops` | see below |
| Offers, the program's digest | none | nothing: they don't contain it |

**Which may change.** Editions 1 and 2 stay at 64: edition 1 has frozen answers there, and nobody gains from edition 2. Edition 3 may change. Its page says so (EDITION.md line 174): the size "belongs to the compiled program and is no rule of this edition". Edition 4 follows edition 3.

Windows and Linux have the same number today. Windows gives the main thread what the linker writes in the header, 2 MiB by default. Linux usually gives 8 MiB. The repository builds for Windows only; the Linux side is a stand-in for tests.

## 2. What one open call takes

SOURCE (`checks/frames.py`, `results/frames.txt`, 1,033 programs):

| Frame in bytes | least | median | most |
|---|---:|---:|---:|
| Edition 3, functions that can call themselves again: Linux | 304 | 416 | 880 |
| the same, Windows | 304 | 432 | 896 |
| Any function of any profile, Linux | 192 | 192 to 384 by profile | 3,312 |

Images that only report have a root of 16 bytes. The two build modes have equal frames. The compiler refuses a frame of 4,000 bytes or more. The certificate's power takes 880.

From the C text and the assembly: 24 bytes for each cell; 72 for the activation, 80 with the patch; 24 for each place of the array that hands over the arguments; 32 for the four parameters, which `-O0` stores; 8 for the counter of the cleanup; 16 for the return address and the saved register; then up to about 24 for alignment and a temporary. Together 152 to 288 beside the cells, on Windows 136 to 328. The added pointer moved no figure in the table.

The rest needs little. With all 64 frames open, runtime and C library used 1,500 to 2,800 bytes more (`results/margin.txt`). The margin assumes 1,048,576. What `main` uses above the entry is not in this figure.

**What else grows with depth:**
- **The record, and this matters most.** Edition 3 wants every operation that waits in every open call, in every record. So the text grows with the square of the depth: 3.6 MB for a chain of 60, 588 MB for 1,000. A `let` that waits is not listed and costs nothing.
- **The way the old printer walks the frames:** the square of the depth for each record. 800 open calls: 10.8 s before the patch, 0.3 s after, equal bytes.
- **The search for a free ticket:** from the start of the table each time.
- **The tables:** 112 bytes for a ticket. For D = 1,187 the certificate has 30,861, some 3.5 MB of zeroed memory, touched once at the end.
- **Two limits on bytes now come first for some runs.** A record may have 4,000,000 bytes; beyond that the run ends with exit 3 and the words `record bytes`. A program whose tuple waits in each call and whose definition has a name of 2,000 letters stops at the guard today, and with the patch it ends there instead. It gives all back either way.
- **The repository's launcher cuts a stream at 8,000,000 bytes** (`machine/launcher.py:23`), and `a1_compare.py:1006` refuses a longer one. The certificate for 33 digits writes 38,777,070. My runs start the programs directly. Through the launcher the certificate would still be cut, whatever the stack allows (INFERENCE, by reading; NOT RUN).

## 3. What the guard protects, and whether the run ends cleanly

It protects the machine stack: a frame past the reserve would end the process without a record. The check of the image promises that D frames, the fill and the margin fit. The guard makes sure there are never more than D.

SOURCE (`checks/guard.py`). The program finds from the evaluator's record alone which call is the first not to fit. For 118 programs, drawn ones and recursive ones, with limits from 1 up to their own depth, all 394 stops were right: the lines before the call are the evaluator's; the call's line says `stack guard`, with one unit held and given back; each open subject has its line; nothing is held before the teardown, by count and by walk. If work runs out at that very call, the work refusal wins, as in the evaluator (197 runs). 11 planted faults, all seen. Two were silent until I made the check stricter: a stop that pays, and a cleanup that forgets a cell.

The other wall, the bytes of a record, ends cleanly too: exit 3 with `record bytes`, whole lines, all given back (`checks/wall.py`, 66 runs).

## 4. The ways

| Way | How deep | Speed | Memory | Text | To prove or test again |
|---|---|---|---|---|---|
| a. A larger fixed number | 261 for every program within today's reserve, since a frame has less than 4,000 bytes. 1,024 would need a reserve of 5.1 MB | none lost above 64 | tables with D | 1 line and the runtime repairs below | every test that stops at 64 |
| **b. A number from the program's frames** | 1,187 for the certificate, 2,300 to 3,400 for small programs, never under 261 | none lost | up to 1 MiB of a stack already reserved; tables 2.5 to 4.4 MB in the examples | 56 lines of Python, 28 of C added | the computation, the tables, the check of the image |
| c1. Cells and activations in an array of our own | with frames of 224 to 256 instead of 304 to 464: 1.4 to 1.8 times b | equal within the noise | the same bytes elsewhere | some 10 lines in the prototype, but the printed grammar and its checker change | every generated body, the reader of the assembly |
| c2. A thread with a stack of its own | as asked. 10,000 frames ran | equal within the noise | reserved, used as needed | about 10 lines and a new system call | the thread's start and end, on both systems |
| c3. No machine stack: one loop over saved places | memory alone | NOT RUN | the same cells | a new printer of bodies | nearly everything |
| d. The start asks | what it asks, up to b | none | tables made at the start | a new member in the offer | a new edition, and the evaluator must know the member |
| e. b with a larger reserve | 9,350 for the smallest frame with 4 MiB | grows with the walk, 6 s for 10,000 frames | address space; used as needed | one linker flag | the pinned link command |
| f. Count bytes, not calls | more than b only where a small function recurses beside a large recursive one | one comparison | as b | the printed bodies get their size | as c1 |

SOURCE for the numbers: `results/options.txt`, `windows.txt`, `reserve.txt`. Way e ran as a Windows program under wine. INFERENCE: the entry on c3, and the gain of f.

**Better than listed (f and g).** f is exact but pays only for mixed programs; in the certificate it gains nothing. g, PROPOSED: each open call has paid at least one unit of work. So a start whose work grant is at most D can never meet the guard, and the compiler could say so.

A larger number alone is not enough, whichever way is taken. With the old printer 800 open calls take 35 times as long. The patch repairs that too.

## 5. How deep do programs go

SOURCE (`checks/survey.py`, `results/survey.txt`): 323 runs of the contributor's examples.

| D that lets this part of the runs end | 50 % | 90 % | 95 % | 99 % | all |
|---|---:|---:|---:|---:|---:|
| all 323 | 6 | 63 | 170 | 666 | 998 |
| the 133 that can call themselves again | 9 | 329 | 666 | 693 | 998 |

Four runs did not end in their minute, so their depths are reckoned or lower bounds.

- **A power:** one call for each bit. A certificate needs bits(n) + 4: 113 for 33 digits, 336 for 100, 998 for 300, about 3,330 for 1,000 (INFERENCE).
- **A list as nested pairs, a sum over a list:** length + 2.
- **A tree:** height + 2. 1,000 leaves need 12 if balanced, 1,001 as a path.
- The power and the sums can be loops with an accumulator, and then they need 5. Trees and lists that are built in order can't, unless the program keeps its own list of what is left.
- The shelf's own prime proof needs 65 for 2^31 - 1, so it stops today.

**1,000 satisfies nearly all.** Way b gives that wherever the frames on the way are under about 1,040 bytes. The largest recursive one in edition 3 has 880.

## 6. The lean

PROPOSED: **way b for editions 3 and 4, with the two repairs of the runtime.** The number is then derived: it is what fits in the stack that is reserved anyway, less the margin that is assumed anyway. Nothing about the link changes. Way e is the next step when somebody needs 1,000 digits.

**The best argument against it.** The place where a run stops then depends on the compiler. Another gcc, another system, or one more `let` in a function moves it: 3,436 on Linux and 3,109 on Windows for one of the examples. A fixed number can be written on a page and frozen, and two builds stop at the same call. My answer: a stop at the guard never counts as agreement anyway, the manifest names D, and one promise can still be written on a page: *at least 261 for every program*. If the owner values equal stops more than depth, 261 for all is the derived fixed number, and it is enough for 33 and 50 digits (113 and about 170) but not for 100.

What triggers another look: a new compiler, a reserve other than 2 MiB, or a program that needs more.

**The coming limit on living memory (DESIGN.md 15.13).** The size of a frame is open there; proposed is one cell plus the most names, operands and results held together. Then L bounds the open calls in the evaluator too, and a run that is too deep ends with a stop that both sides know. The guard stays necessary for a large L. PROPOSED: the compiler can take the largest quotient c of a frame's bytes and its size in cells. If c times L fits in the room, the guard can't fire, and such a run is never incomplete for want of stack. That needs the measured frames, as way b does. A fixed 64 would cut most such runs before L does.

## 7. The patch

`patches/1-depth.patch` applies to the base commit. `patches/1-depth-after-seven.patch` is the same change for a tree that has the seven operations; only the lines around it differ. `patches/2-tests.patch` has the tests.

- `a1_bundle.deepest`: the largest number of frames whose worst chain fits in R - M - 4,000 bytes. 64 at least. Both modes get the same number.
- A bundle that only sizes keeps 64. So do the tests that build from it: that is why the 18 starts and the others above stay as they are. The images of the real two-step build get the new number.
- `calls.py` sizes the tables with it, `check_image.py` reads D from the manifest.
- The printer goes up the frames once and down by a link. The search for a ticket begins at the lowest place that can be free.
- EDITION.md of edition 3 is left alone, since `reference/lean/E3/checks/pins.json` has its digest. Its "64 there" is then out of date. PROPOSED for its next opening: "Its size belongs to the compiled program, whose manifest names it".

- A reader who had not written the patch attacked it. They found no fault in the search for tickets, in the links or in the tables: 234 more runs with assertions built in. Their finds are in this text: the two limits on bytes, and the two remarks that follow.
- OPEN: `development/stream_compare.py:351` asks of a stop at the guard only that at least 64 activations came before. With a larger D that is a weak test. It should take D from the manifest.
- The compiler gets slower for large recursive programs: 1,000 definitions cost some 10 to 20 seconds more, since the tables are summed level by level. Ordinary programs: some hundredths of a second.
- `1-depth.patch` and `2-tests.patch` must go in together; without the second, `a1_frames.py` fails for want of the new member.

What was run:

| Check | Runs | Result |
|---|---:|---|
| Old image against new: 500 drawn programs, the stored ones of edition 3, the recursive ones (`before.txt`) | 2,526 | where the old one didn't stop at the guard: 2,414 the same bytes and exits, 54 refused with the same words. Where it did: 54 give the evaluator's record, 4 stop deeper |
| Certificates of 33 and 50 digits, both observers (`primes.txt`) | 4 | each whole record is the evaluator's |
| Of 100 and 200 digits, ordinary | 2 | the same |
| Of 300 digits | 1 | returns 1 in 4.4 s. The evaluator: NOT RUN |
| Editions 1 and 2, the text that the C compiler gets, 2,176 bundles (`older-editions.txt`) | | the same |
| New test `a1_deep.py`: 11 starts, 8 planted faults (`a1_deep.txt`) | 52 | all right, each fault seen |
| `a1_frames.py` with the new cases, 9 planted faults (`planted-frames.txt`) | | passes, each fault seen |
| The repository's own tests of milestone 2, 23 files (`repository-tests.txt`) | | as before the patch. Two end, before and after, where they read the assembly of the pinned compiler |
| Windows programs under wine, one at its full 3,109 frames (`windows.txt`) | 12 | the same bytes as on Linux |

NOT RUN: the pinned compiler, a real Windows, the reader of the assembly, `check_pins.py` (it wants the pinned compiler), the launcher, 1,000 definitions through a real build.

## Found on the way

- SOURCE: **the drafted patches for the seven operations don't compile for Windows.** They have a member `far` (`a1.h`, `a4_event.h`, `a1_records.c`), and `<windows.h>` makes that word empty. My Windows runs of the certificate rename it. PROPOSED: rename it in the draft. The pinned compiler: NOT RUN.
- INFERENCE: in a deep run the records cost more than the calls. A shorter record would matter more than a deeper stack from about 1,000 open calls on.
