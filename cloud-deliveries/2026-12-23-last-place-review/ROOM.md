# Near the limit of 4,000 bytes a frame

SOURCE unless marked: measured with mingw's GCC 13 at -O0. The pinned compiler: NOT RUN.

## Where it happens

A definition that waits for a call into a group keeps an array for the group's widest call, 24 bytes a place. Before the change the array had its own call's width. So the caller, not the group, grows. An entry that reads m values into a tuple beside one call with one argument (`tools/edge.py`):

| Widest call of the group | Bytes more in the caller | Most reads that fit, 153 before the change |
|---|---|---|
| 1 or 2 arguments | 16 less | 153 |
| 4 | 32 | 151 |
| 8 | 128 | 147 |
| 16 | 320 | 139 |
| 32 | 704 | 123 |
| 64 | 1,472 | 91 |

A definition that hands its call over gets smaller at the same time, since it needs no array for it.

## How likely is it

**For the programs we have: it doesn't happen, by a wide margin.**

| Programs | Largest frame before | After | Image lost |
|---|---|---|---|
| the 13 examples (one builds on neither tree) | 2,304 | 2,208 | none. The most that any definition grew is 96 bytes. The widest call has 16 arguments |
| 1,000 starts of edition 3 in the repository | 2,800. Half are below 304, 99 of 100 below 1,136 | the same | none |

To lose its image, a definition must already use 4,000 bytes less 24 for each argument of the widest call. With 16 arguments that is 3,600, more than half as much again as the largest example. Programs written by a script could get there: one site for each case, hundreds of sites in one definition.

## Refuse, or build it the old way?

| | What happens to such a program | Judgment |
|---|---|---|
| Refuse (the patch) | No image, and the words are "definition_1 frame reaches stack probe boundary". They don't say that the group is the cause | honest. But a program that could be built yesterday can't be today, though nothing in it changed |
| Build this group the old way | An image, whose loop stops at 64 frames | **no.** Whether a loop ends would hang on some bytes in a caller that has nothing to do with it. The next small edit changes it, and nobody sees why |
| **Put the array into the driver** | The caller is as large as before the change. The driver needs 24 bytes for each argument of the widest call. The definition that takes this call needs the same for its parameters and more besides | **the case is gone.** I found no program that loses its image by it |

**My lean (PROPOSED): the third, as [patches/2-room-in-driver.patch](patches/2-room-in-driver.patch).** It goes on top of the patch for main and on the one for the nine. It is 45 lines more and 29 fewer. It also ends nit 1 of [LINES.md](LINES.md), because the size of the array now stands in one place and is counted anew there. Its price is one more move of the arguments for each call that waits.

| Tried on it | Result |
|---|---|
| frames of the callers in the table above | the same as before the change. All 153 reads fit at each width |
| frame of the driver, for 1 to 64 arguments | 80 to 1,600 bytes, and always less than that of the definition which takes this call (208 to 1,744) |
| drawn programs | 160 under edition 3 and 200 under a4-pair on the nine: all equal, but one that meets a limit of the printing which it also meets on main |
| calls that wait 61 to 200 deep | as with patch 1 |
| `a1_hand.py`, `plan_runs.py`, `a1_compared.py` and the three tests of shapes | exit 0 |
| the image check on 120 programs, mingw | every right text taken; four wrong drivers refused (`tools/carry.py`). The fourth, a carry in each turn, was taken at first. I closed that |

It needs its own reader, since I am its author. Without it: refuse, and let the message name the group and its widest call.
