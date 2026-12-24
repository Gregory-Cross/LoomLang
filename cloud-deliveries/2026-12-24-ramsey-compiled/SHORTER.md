# Would a short record do?

Only a plan. Numbers of calls are counted by [graph/steps.py](graph/steps.py), whose model of B's search gives B's 28,000 calls. Lines and bytes are INFERENCE: B's run has 93 lines a call and 2.5 KB a line, and I reckon 40 lines a call for the new search.

| | Calls red + blue | Lines | Record | New to prove |
|---|---:|---:|---:|---|
| B as it is | 13,324 + 14,676 = 28,000 | 2,617,678 | 6.46 GB | – |
| 1. jump to the next candidate | 5,945 + 5,927 = 11,872 | ~475,000 | ~1.2 GB | little |
| 2. blue only through the changed edges | 5,945 + 421 + 656 = 7,022 | ~280,000 | ~0.7 GB | moderate |
| **3. both colours through the circle** | 560 + 421 + 656 = **1,637** | ~70,000 | **~0.17 GB** | moderate |

**1. Jump.** 16,128 of B's 28,000 calls only step over a point. The lowest digit of C is `C and (C xor (C−1))`, a power 2^i. Its i comes from one division and one look into a table: the remainders of 2^0 … 2^51 by 53 are all different. The rest is the same `and` of rows. The proof: "take the least element" in place of "include or skip".

**A symmetry of the graph itself: there is none** ([graph/GRAPH.md](graph/GRAPH.md)). B is right that its shortcut "one point may be 0" is unsound here.

**But the graph is a circle with 16 changes, and the circle has the symmetry.** The input is then the set of distances and the 16 edges, not 42 rows. Three facts:

- *Blue.* A blue five of the final graph that uses no changed edge was blue on the circle, so it can be turned until it holds 0. A search through 0 finds none: 421 calls. One that uses a changed edge lies in the common blue neighbours of its ends: 16 searches for a triangle, 656 calls.
- *Red.* The changes only take red away. So a red five of the final graph was red on the circle, a turn of one that holds 0. There are 5 of these, found in 560 calls.
- *Killing them.* For each of the 5 all 43 turns must hold the deleted point or a changed edge. That is one `or` of turned 43-digit numbers, 20 for the edges and 5 for the point: a few hundred lines. Checked with whole numbers in steps.py: all five come out full.

**The price in the theorem:** turning keeps distances (one lemma for every circle graph), and the three facts above. My guess is 150 lines of Lean over B's search lemma. The theorem would speak of graphs of this form only; B's speaks of every graph. So it is a second program, not a replacement.

**What it buys:** 0.17 GB would have passed B's limit of 512 MiB, and the evaluator would need about 4 seconds. It still wouldn't fit the 64 MiB of `examples/run.py`.

**Considered and not advised:** all edges at once in one long number (435 lanes of 42 digits). It needs fewer steps, but each line then carries numbers of 5,500 decimal digits, and the record grows instead.

**Lean?** With the circle route the evaluator's record becomes something a person can keep and send: about 35 times shorter. For the bound itself nothing is gained: Lean's kernel checks B's 28,000 calls in seconds.
