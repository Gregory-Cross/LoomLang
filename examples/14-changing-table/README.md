# A table that changes

The program keeps a table of numbers, all 0 at first. It changes places of the table, then reads places, and adds up what it read. A position counts from 0.

An input is `[n, changes, reads]`: a table of n places, at least one, the changes in order, the reads. A change is `[position, number]`, a read is a position. In [input-1.json](input-1.json) the table has 4 places. Place 1 becomes 7, place 3 becomes 5, place 1 becomes 9. Then places 1, 3 and 0 are read: 9 + 5 + 0 = 14.

A Loom tuple can't be changed, only written anew, and a chain of pairs takes k steps to its k-th place. So the table is a tree. Each fork is a tuple of four smaller trees, each leaf `leaf.0(…)` holds one number. The way to a place is its position in base 4, highest digit first: from 0 to 63, place 27 is 123 in base 4, so branch 1, then 2, then 3. `run.py` writes each position as such a way, `way.2(way.3(way.4(way.0(⟨⟩))))`, where `way.1` stands for branch 0 and `way.0` ends it. A position that isn't below n it refuses, and nothing is run. So it does with a number of more than 4096 binary digits.

`read` and `change` are definitions by rules, one for the end and one for each branch. Trying rules costs nothing, so no position is ever compared. `change` writes one new fork for each digit and takes over the other three branches; the old tree stays as it was. A way that is too short or too long fits no rule, and the run ends in a failure.

Why a read gives the last number written: ways of equal length are the same only for the same place. If two ways have the same next digit, both go into the same branch, which is a smaller tree. If not, the read goes into a branch that the change took over unchanged. At the end of the way stands the new number. This is an argument by induction on the length of the way, and Lean has checked it: [what is proved of this program, and what isn't](../../reference/lean/E3-shelf/README.md).

**If you use `read` and `change` in a program of your own.** You may rely on this, whatever values you store: after a change a read at the same way gives the new value, and at every other way what it gave before. But the two check only what they meet on the way:

- The program doesn't know n. A table for n = 5 has two levels, so 16 places. A read of place 7 gives 0, without a failure. That place 7 isn't there only `run.py` knows; your program must compare the position with n itself.
- A tree of a wrong shape can be read without a failure too. If a fork has five fields, the fifth is never read, and the next change through this fork drops it. If a fork has too few, a change puts none in their place. So make your tables with `zeros` and `change` only.

**Why four branches.** An earlier version of this program compared positions, as in a search tree with two branches. For n places, n changes and n reads, in work:

| n | compares positions, 2 branches | follows a way, 2 branches | 4 branches | 8 branches |
|---|---|---|---|---|
| 4 | 2,454 | 650 | 560 | 716 |
| 16 | 15,574 | 3,358 | 2,969 | 4,149 |
| 64 | 90,117 | 17,374 | 15,559 | 17,563 |
| 256 | 504,456 | 86,451 | 77,498 | 94,869 |
| 1024 | 2,628,495 | 415,253 | 371,413 | 478,140 |

Only the program with 4 branches is in this repository. The rows for 256 and 1024 can't be repeated with `run.py`, which keeps the whole record and stops at 64 MiB: in the trials with 256 places, 100 changes and 100 reads worked and 130 of each gave `No answer`. With 1024 places even 100 of each gave `No answer`. At 1024 places with 500 of each the input already gave `Nothing compared`.

Most of the gain comes from the ways, not from the four branches. It isn't all free: `run.py` finds the digits outside of Loom, where nobody counts them, and the input is longer.

Try a table of 4 places with the one change `[2, 8]` and the reads `[2, 2]`: the answer is 16.

| Input | Ending | Paid |
|---|---|---|
| [input-1.json](input-1.json) | `Result: 14` | 478 work and 43 construction |
| [input-2.json](input-2.json) | `Result: 510` | 3174 work and 339 construction |

```sh
python3 examples/run.py 14-changing-table
```

Back to [the shelf](../README.md).
