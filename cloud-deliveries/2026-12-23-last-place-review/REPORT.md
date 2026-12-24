# The reader's report on calls in last place

SOURCE means run here on Linux (gcc 13, mingw 13, OCaml 4.14.1) or read at the place named. The rest is marked.

| Question | Verdict |
|---|---|
| **The patch for main, as code** | **PASS WITH NITS.** I found no wrong record and no lost value. One nit should go in with it: [patches/4-room-check.patch](patches/4-room-check.patch), two lines, or patch 2 in its place |
| **May it go into edition 3?** | **Only with the owner's yes.** Two frozen places speak against it, and the delivery names one. My lean: edition 4 and later only, which is built and tested here |
| **On the nine patches of edition 4** | The author's patch for the seven **fits as it is**. All tests of both editions end as they should |
| **Lost images near 4,000 bytes** | Doesn't happen to any program we have. It can be avoided altogether: [patches/2-room-in-driver.patch](patches/2-room-in-driver.patch) |
| **Windows, the pinned compiler** | **NOT RUN.** 14 points and one question: [WINDOWS.md](WINDOWS.md) |

## Still open

1. **Owner: may compiled programs of edition 3 do for other definitions what the page allows "only to self"?** The question, the options and their costs are in [OWNER.md](OWNER.md). The sentence binds how a program is run, not what its record says. The place that the delivery misses is line 102 of the frozen contract: "Report each tail call between distinct definitions in a cycle as ordinary with its depth cost."
2. **Owner: a sentence in edition 4 before its freeze, whatever the answer to 1 is.** Edition 4's page takes both places over from edition 3, so its freeze would freeze them again. Today it is one row in a table: [patches/3-sentence-for-edition-4.patch](patches/3-sentence-for-edition-4.patch).
3. **Patches 2, 4 and 5 and the variant for edition 4 are mine**, so they need another reader. All are PROPOSED.
4. **The list of handed-over calls** is missing in the build's manifest. DESIGN.md 10.5 and the contract ask for such a report.

## The seven other parts

| Part | Result |
|---|---|
| 1. My own list | [OWN-LIST.md](OWN-LIST.md), pushed before I opened the patch. I expected a shared frame. The patch has a small driver for each group instead, which is the better design: the danger that a move overwrites a later argument is gone |
| 2. Line by line | [LINES.md](LINES.md), with six nits |
| 4. Drawn programs | **3,000 programs, groups of 2 to 6: 5,998 runs equal to the evaluator.** The other 2 are one program whose answer is too long to print, also without the patch. In 1,651 programs a call was handed over, 74,431 times in all. 400 more in the development build: equal |
| Stops | 24 programs, 14,618 runs equal: each event at its three boundaries, each exact grant and one less |
| Memory refused | 60 programs, 4,984 runs: all exit 3, whole lines, all given back |
| Depth | equal up to 62 waiting calls. From 63 on a stop for the stack, and the lines before it are equal. The last frame can still hand over 1,000 times |
| 5. Near the limit | [ROOM.md](ROOM.md). The largest frame is 2,304 bytes in the 13 examples and 2,800 in 1,000 starts |
| 6. 300,000 turns | **The whole stream is the evaluator's, byte for byte**: 10.1 GB with two definitions, 8.4 GB with three. The compiled program had 1.8 MB, as at 3,000 turns. The evaluator had 2.6 and 3.0 GB |
| 7. Planted faults | 24 of mine: 19 noticed by kept tests, **5 by none**. Two of these five let a program write past an array. [FAULTS.md](FAULTS.md), closed by [patches/5-kept-tests.patch](patches/5-kept-tests.patch) and patch 4 |
| 8. Edition 4 | [NINE.md](NINE.md) |

## Where I differ from the delivery

- It says that only 5 starts of the repository have such a call. I count 38 among the 1,000 different programs that can be built, and six of the 13 examples have 2 to 33 of them. In none of the examples do they form a circle.
- It says that no record can show the difference. No record of a finished run can. The output of a compiled program that used to stop at 64 frames does change, but such a stop never counted as agreement.
- Its tools need two files that it doesn't hold, so its counts can't be made again from it.

## Which patches, in which order

| Answer to question 1 | On main | On the nine |
|---|---|---|
| Yes, edition 3 too | the author's `1-last-place`, then 2 and 5 | `1-last-place-on-nine`, then 2, 5 and 3 |
| No, edition 4 only | nothing | `1-last-place-edition-4-only-on-nine`, then `2-room-in-driver-edition-4-only`, then 3 |

Who doesn't want patch 2 takes patch 4 in its place. Each of these rows was applied here without an error. Digests: [patches/SHA256SUMS](patches/SHA256SUMS).

## NOT RUN

Windows; levels above -O0; sanitizers; the loops of 300,000 turns with `linked-exact` or on the nine (there 6,000 turns); patch 2 against the test sets of both editions; patch 2 for edition 4 only, beyond 100 programs and the image check on 40.

**How to run it again:** `tools/rig.py` needs `TREE` (a tree with the patch), `EVAL` (the evaluator that `linux-quickstart.py` builds) and `WORK` (a new folder). Then for example `python3 -B tools/drawn.py 1 750`. The results are in `results/`.

**Subagents:** none. The machine has four cores and the runs filled them, so I did the parts one after another.

Lessons: plant faults in the sizes too, not only in the steps. The right tree had the right sizes, and just there no kept test would have seen a wrong one; a number that printer and checker take from one plan is not checked.
New ideas: (PROPOSED) (1) try `musttail` with the pinned GCC 16.2 (`tools/musttail.c`): clang 18 does it at -O0, and then the drivers can go (compiler); (2) run the 13 examples as compiled programs in the kept tests, since they are the only programs here that weren't written as tests (tests); (3) compare long streams while both programs run, block by block, as `tools/long.py` does: 10 GB need no disk and 12 minutes (tools); (4) let a refusal for a frame name what fills it, for example the widest call of a group (compiler).
