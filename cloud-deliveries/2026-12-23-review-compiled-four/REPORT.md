# Review of the compiled side of edition 4

| Patch | Verdict |
|---|---|
| `patches/3-compiler.patch` | **PASS WITH NITS**: one line, finding 1. `fix/3-seen.patch` is that line |
| `patches/5-last-place.patch` | **PASS** |
| `last/3-shift-zero.patch`, the parts in the machine, the runtime and the emitter | **PASS** |

These hold for the bytes whose sums stand in `patches/SHA256SUMS` and `last/SHA256SUMS` at `9080ce65ade742647438f297fb2894153f9ae43d`, on Linux with GCC 13 and OCaml 4.14.1. The reviewer wrote none of it.

**Still open**
1. **The nit of patch 3** (finding 1).
2. **For the owner or the session that mends the page**: if point 1 (`last/1-points`) goes in, the page lacks one sentence (finding 2). Without it the compiled programs' own stop at an `add` or a `sub` counts as a difference by the page, though our judges take it.
3. **Windows: NOT RUN**, all of [WINDOWS.md](WINDOWS.md), twelve questions.
4. **Five of the reviewer's fourteen faults pass every kept test that ran** (below). No verdict hangs on that.

## Findings

**1. The whole `plan_runs.py` fails from patch 3 on.** SOURCE. Its own first line says to run it without arguments. On main it ends with `plan runs: pass`; after patch 3, after 5 and after each patch of `last` it ends with `FAILED, or other counts than SEEN and NEVER`, exit 1. No program differs: one stored row of counts is old. INSTALL.md runs only the parts `trees` and `kept`, so its steps don't show it. In `compiler/m2/development/plan_runs.py`, line 1421 after patch 3:

~~~
old:     "random-e4": {"ends: construction": 2089, "ends: result": 757, "ends: stack guard": 1, "ends: work": 4713, "equal": 7560, "events": 117809},
new:     "random-e4": {"ends: construction": 2070, "ends: result": 773, "ends: stack guard": 1, "ends: work": 4683, "equal": 7527, "events": 111613},
~~~

With it the whole test passes after patch 3, after patch 5 and with all patches. The counts are the same with Python 3.11, 3.12 and 3.13; 3.14 is NOT RUN. The patch applies at each of these places. **Put in as a last step it leaves the table of names in INSTALL.md right for the steps before it; put in earlier, each later name of `compiler` changes.**

**2. The stop for lack of storage at `add` and `sub`.** SOURCE. E4-e with point 1 wants the line "exactly" as that of a stop at `hold`. By MEMBERS (`primitive`) `add.natural` and `sub.natural` keep their route there. The compiled program writes `"route":"unreached"` (`a1_records.c`, line 715, on purpose, as in edition 3), and `run.py` and `a1_compare.py` expect just that. All 1,360 such stops that were seen differ from the page in this one member and in nothing else. The code and the judges agree, so PROPOSED: mend the page, in E4-e behind "and after it the lines that follow a stop.":

> In the line of such a stop all three members of `primitive` are `unreached`, for `add` and `sub` too.

Then the digests that name EDITION.md have to be made anew.

No other fault was found in the source. [SOURCE.md](SOURCE.md) holds each item of the frozen list against the code.

## What was run

All SOURCE, with the reviewer's own programs in `checks`, none of the author's. Whole records and exits are compared with the reference evaluator, and after each run the storage must be back.

| Question | Runs | Outcome |
|---|---:|---|
| every operation on 39 × 39 edge numbers, at every way out | 137,577 | 133,055 agree. 4,522 are left shifts by an amount of more than 62 digits, not certified: exit 3, `quote capacity`, and the lines before agree |
| 400 drawn programs, 361 of which hand calls over | 3,195 | all agree |
| 120 more in the development build, 40 under the address and undefined-behaviour checks of GCC | 1,278 | all agree |
| the arithmetic alone against Python, each field of the quote and each range, every buffer with its exact size | 260,000 | all agree |
| the n-th request for storage fails, once or from then on, for every n of 23 starts with 7,365 requests | 14,730 | exit 3 each time, all given back; 10,616 a true beginning, 4,114 with the program's own stop, 1,360 of these as in finding 2 |
| standard output breaks off, alone and with storage that fails | 1,656 | exit 3, nothing after the break, all given back, the first status stays |
| the bound on open calls at D−3 … D+5, stack of 2 MB, editions 3 and 4 | 48 | right up to D, then byte for byte the stop `stack guard` |
| the same grid in part, and 12 drawn programs: after patch 3 alone, after patch 5 alone | 2,942 and 14,262 | all agree but 87 and 960 at the same limit |

The kept compiled tests pass here too: `a4_compared`, `a4_set` whole, `a1_deep` and `a1_frames` after patch 3; these, `a1_hand` and `a4_ends` after patch 5 and with all patches.

Programs older than edition 4: of 2,416 starts in the repository 459 are refused alike. The other 1,957 were built in both trees. **Editions 1 and 2: the assembly of all seven units is the same, 547 programs.** Edition 3, 1,410 programs: the C text of the program is the same but for D, which rises for 106 of them. Its assembly differs only in offsets into two structures that have one more member each; four of the seven units are the same. In `m1_runtime` and `m1_records` two things changed besides, and both serve the depth: the search for a free ticket starts at the lowest free one, and the list of open calls is walked once. Both give the same tickets and the same lines.

Storage: [MEMORY.md](MEMORY.md). The machine's count agrees with what the C code asks for, block for block and hold for hold. It doesn't count digits and buffers.

## Fourteen faults

Each planted alone, against `a4_compared`, `a1_hand`, `a1_deep`, `a4_ends`, `a4_set`; those that pass, also against `a4_set` whole, `a1_frames`, `a1_compared`, `plan_runs trees` and the twins. `results/faults.txt` has every pair.

| Fault | Kept test that sees it | PROPOSED |
|---|---|---|
| **4** the buffer of a product or division is never given back | **none** | count the requests, as `checks/shim/wrap.c` does |
| **5** quotient and remainder stay when there is no room for the pair | **none** | a division whose n-th request fails, for each n |
| **6** the length limit comes before a stop at `hold` | **none** | the start `starts/hold-long.json` in `a4_ends` |
| **7** what is spent counts only modulo 2³² for a certified stop | **none** | the start `starts/spent.json`; the evaluator needs minutes for it, once |
| **11** no room for the buffer is told as a stop `memory guard` | **none** | as 5, on a division that C refuses |
| 9 the depth leaves out the drivers' frames | `a1_frames` | |
| 1, 2, 3, 8, 10, 12, 13, 14 | one or more of the first five | |

The reviewer's own checks see twelve of the fourteen; 8 and 12 passed the small part that ran against the faults. `a4_limit` and the tests that need a plan did NOT RUN against them.

## NOT RUN

- Everything of [WINDOWS.md](WINDOWS.md); images at another level than `-O0`, which is the level of the build.
- `check_image.py` on a real image. Its checks of the text ran inside `a1_hand.py`, with assembly for the Windows calling convention made on Linux.
- A program whose rules may not match: the emitter refuses it, in edition 3 as well.

No part went to another agent.

**How to repeat:** `TREE` is a tree with the patches, `EVAL` the folder of `linux-quickstart.py`, `WORK` a scratch folder; then `python3 grid.py production 0/4`, `progs.py production 1000 1100`, `starve.py production funded`, `nat_fuzz.py 1 20000`, `probes.py`, `deep.py a4-pair production 0`, `cut.py`, `memory.py`, `faults.py all`. `kept.py` runs the repository's compiled tests on Linux. For a tree without `shl.zero` set `OLD_SHL=1`.

Lessons: a check that takes "the program met a limit" for a harmless answer hid a planted fault until it had to say which limits it expects; count endings by kind and name the ones that may occur.
New ideas: let every image built for a test count its requests for storage and refuse the n-th, by linking `checks/shim/wrap.c` (tests of images: finds lost buffers and wrong ways out, which the live record can't show); run every test in INSTALL.md the way its own first line says (install pages: finding 1 stood there unseen).
