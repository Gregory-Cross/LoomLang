# The four largest parts: what is done too often, and what happens without it

PROPOSED: [five patches](patches), for a tree with the ten patches of `last-form` and patch 1 of `short-run`. They touch the runtime only. 1 to 4 apply forwards and backwards and give the same tree; 5 comes after them. `short-run`'s patch 2 fits on top of 1 to 4.

| Patch | Part | Done too often | The change | Lines |
|---|---|---|---|---:|
| [1-numbers](patches/1-numbers.patch) | arithmetic, 33 % | The width of a sum or difference digit by digit, with two calls for each digit; a comparison likewise. Edition 4 records only the ends of each range, a note records nothing, so nobody asks for the single digits | 32 digits at a time. Edition 3 **with** a record keeps the old way, since its record lists each digit. In `a4_nat.c` a call for each word becomes a macro | +55 −5 |
| [2-paying](patches/2-paying.patch) | paying, 23 % | Five empty structures cleared at each step, two of them right after they were empty already; two names compared for an observer that isn't there | Clear with `memset`, or not at all where it is empty; ask once at the beginning whether there is such an observer | +15 −7 |
| [3-owners](patches/3-owners.patch) | owners, 21 % | A ticket cleared the slow way; each count made by two calls | `memset`, one call | +12 −3, one text in a test |
| [4-allowance](patches/4-allowance.patch) | comparing, 8 % | The allowance is a text like "1000000000". It is read again, digit by digit, at each comparison, one to three times a step | Read it once, keep the number | +28 −29, five texts in tests among them |
| [5-note-optimised](patches/5-note-optimised.patch) | all | – | For a **note** only: the runtime is compiled with `-O2`, the program's own text as ever. A note is no evidence, and the bound on open calls rests on the frames of that text | +5 −2 |

## Times without a record

Share of today's time. First the median of 5 to 13 rounds in turn, in brackets least against least. Whole tables: [times](results).

| | 1 numbers | 2 paying | 3 owners | 4 allowance | **1 to 4** | **1 to 5** |
|---|---:|---:|---:|---:|---:|---:|
| 08-a | 0.80 (0.64) | 0.95 (0.91) | 0.96 (0.86) | 0.86 (0.74) | **0.57** (0.54) | 0.48 (0.29) |
| 08-b | 0.73 (0.78) | 1.13 (0.94) | 0.94 (1.03) | 0.82 (0.80) | **0.49** (0.45) | – |
| 10-a | 0.42 (0.39) | 0.87 (0.81) | 0.91 (0.76) | 0.92 (0.74) | **0.31** (0.29) | 0.21 (0.19) |
| 10-b | 0.33 (0.34) | 0.89 (0.93) | 0.93 (0.97) | 1.05 (1.02) | **0.23** (0.22) | – |
| 13-a | 1.00 (0.97) | 0.88 (0.91) | 0.94 (0.90) | 0.86 (0.82) | **0.71** (0.82) | 0.46 (0.45) |
| 13-b | 1.00 (0.80) | 0.91 (0.71) | 0.95 (0.69) | 0.88 (0.65) | **0.75** (0.63) | 0.48 (0.46) |
| 16-a | 0.83 (0.66) | 1.31 (0.84) | 1.06 (1.01) | 1.40 (1.01) | **1.01** (0.79) | 0.22 (0.20) |
| 16-b | 0.73 (0.83) | 0.92 (1.47) | 1.12 (1.48) | 0.84 (1.14) | **0.76** (0.94) | – |
| 19-a | 0.98 (0.92) | 0.89 (0.90) | 0.67 (0.78) | 1.01 (0.86) | **0.85** (0.73) | 0.59 (0.44) |
| 19-b | 1.00 (0.81) | 0.91 (0.79) | 0.91 (0.80) | 0.84 (0.79) | **0.75** (0.67) | – |
| 20-a | 0.98 (0.98) | 0.61 (0.67) | 0.79 (1.05) | 0.87 (0.94) | **0.67** (0.55) | 0.40 (0.44) |
| 20-b | 0.95 (1.04) | 0.80 (0.81) | 0.92 (1.03) | 0.87 (0.88) | **0.78** (0.52) | – |
| middle, gcc (with the graph on 42 points) | 0.95 | 0.89 | 0.94 | 0.87 | **0.71** | 0.43 |
| middle, clang | 0.92 | 0.96 | 0.99 | 0.92 | **0.71** | NOT RUN |

**Don't trust a single figure by less than 0.15.** Patch 1 can't change program 19, which has no arithmetic, and still its least time went from 1.00 to 0.81 once. Patches 2 to 4 can't change 16, and there stands 1.47. What I rely on: the bold column, patch 1 on 08, 10 and 16, and the middle of each column.

- **Together 1.2 to 4.3 times faster (16-a alone swings between 0.79 and 1.01); with all five 1.7 to 5 times.**
- **Patch 3 isn't worth it.** 6 % with gcc, nothing with clang. I would leave it out. Without it, in a later and quieter row of five rounds: middle 0.69 (0.33 to 0.90) instead of 0.65, and with patch 5 instead of it 0.42 (0.20 to 0.51). Its 1,620 runs with the record are the same too ([times-without-3](results), [same](results/same-without-3.txt)).
- **Counted instead of timed** (valgrind, small inputs of 08, 10, 13, no noise): instructions for each step fall from 2,470–2,820 to 1,990–2,040. Patch 4 alone takes 13 %. Patches 2 and 3 take 3 % each: the slow clearing is few instructions that take long.
- **`-O2` on everything, no patch:** 0.25 to 0.55. With patches 1 to 4: 0.16 to 0.6 (gcc), 0.14 to 0.36 (clang) ([table](results/times-O2.txt)). **So the option brings more than all four patches**, and each helps the other.

## Times with the record on

Share of today's time, inputs whose record takes 0.2 to 2.8 s, thrown away.

| | 1 to 4 | `short-run`'s patch 2 | both | `-O2`, no patch | `-O2` and all |
|---|---:|---:|---:|---:|---:|
| middle | **1.02** | **0.64** | 0.62 | 0.57 | **0.33** |
| from, to | 0.89 to 1.05 | 0.60 to 0.73 | 0.55 to 0.69 | 0.56 to 0.60 | 0.28 to 0.34 |

**With the record on, the four patches bring nothing** that stands out from the noise. The record is 97 % of that run, and they save in the other 3. There only writing each line once and the option help.

## Is everything the same?

| Compared with today's build | Runs, both observers | Different |
|---|---:|---:|
| record, exit and standard error: shelf (46 starts) and edition 4's set (895). Each patch alone, all four, gcc; none and all four, clang: 7 builds | 1,620 each | **0** |
| the same, patches 1 to 4 with `-O2`; patches 1 to 5 | 1,620 each | **0** |
| edition 3's set (434 starts), patches 1 to 4 | 524 | **0** |
| notes of all these starts: patches 1 to 4; 1 to 5; `-O2` with and without patches | 2,144 each | **0** |
| patches 1 to 4 against edition 4's **frozen answers** (exit, length, SHA-256) | 1,530 of 1,536 | 6 end at a limit of the build with exit 3, as today |
| the same runs with the line of the live counts read too: all four with gcc and clang, all five, all but patch 3 ([same-live](results/same-live.txt)) | 1,620 each | **0** |
| the new width against the old one: 4 million random pairs, sum and difference, as in edition 4 with its ranges and as in a note of edition 3 | 16 million | **0** |

131 of the 941 starts aren't compiled, today as after; 172 of edition 3's 434.

**Planted faults.** A sum's width one too small when it runs over a full word: 6 of 1,536 runs differ. A shortage of 1 overlooked: 364 differ. An allocation counted twice in `live.c`: 82 of the shelf's 84, seen only by the live counts. The first figure is small: **the sets hardly reach the edges of words**. [nat.c](checks/nat.c) does, and could become a kept test.

**Kept tests.** The 23 that build images, planted faults and all, on the tree with patches 1 to 4, through the stand-ins of `edition-four-final`: all exit 0 ([list](results/kept-tests.txt)). `a1_release` needs Windows; with a stand-in for that it passes too (54 cases, 23 planted faults). **It first failed, by my doing:** patch 3 changed a line in which that test plants a fault. Nothing would have said so on Linux. [anchors.py](checks/anchors.py) now looks for such lost places in all kept tests: none left in 1,092 texts, and it finds the one that I had made.

**A second reader**, a subagent that had only the patches and the two trees, found all five sound. It read every place that writes a ticket, tried 1,062,882 pairs at the edges of words, and ran 35 starts of editions 1 to 4 with each of the first 45 requests for memory refused in turn, 3,555 runs: no difference. It also found that my comparison left out the live counts; the row above closes that. Its remarks, not acted on:

- No kept test plants a fault in the new digit code. A wrong carry at the edge of a word is the one to keep.
- `run-note.py` stops at any warning. With `-O2` another gcc may have a new one, and then there is no note. The runtime could be compiled without `-Werror` there.
- "A free ticket is empty" holds during one run. Two runs in one process would break it; the comment could say so.
- Not looked at by it: the planted builds A433 and A434, which may take an occupied ticket. The new lines of patch 2 are for editions 3 and 4 only (`LOOM_A3`). Whether those two faults are ever planted there I didn't check either.

## The proof about C texts

**None of these patches asks for a change in the proof.** `text-theorem-four` speaks of the text that the compiler writes for a program. That text is the same, byte for byte, in all 2,162 cases tried ([text.py](checks/text.py)).

But it *supposes* 25 sentences about C and the runtime, which were tried on today's runtime and aren't proved. **Those trials have to be run again** (NOT RUN here): `r_step` for patches 1, 2 and 4, and what is said of releases for patch 3. That also holds for `-O2`, which those trials have only used for the text and not for the runtime.

What would touch the proof itself: working out `landing` in the compiler, or keeping small numbers in plain variables ([04](04-leave.md), [05](05-wall.md)).

## Found on the way

**In `short-run`'s patch 1** a run that ends early jumps past the first value of `cause`, and the note is then given a variable without a value. It isn't used in that case, so nothing wrong comes out, but C doesn't define it. gcc says so only with `-O2`. Patch 5 mends it in one line; the mend is wanted also without the rest.
