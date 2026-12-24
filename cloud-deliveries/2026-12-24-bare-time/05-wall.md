# The wall: the same payments, by hand

SOURCE. [graph.c](wall/graph.c) is program 20 written by hand in C, all of it, with every payment of edition 4 in the same order: 110 lines. A number is one machine word. There are no blocks, no owners, no tables and no texts.

**It pays the same.** Work, construction and number of steps are equal for the graphs on 42, 53 and 61 points, for example 143,639,650 and 13,938,650 in 11,108,050 steps. With 60 allowances drawn at random it stopped each time at the same step for the same cause as the compiled program ([stops.py](wall/stops.py)): 28 times for work, 32 for construction. My first version had one payment too many in one loop, and the sums showed it.

| Milliseconds, gcc | 42 points | 53 points | 61 points |
|---|---:|---:|---:|
| today (least time) | 580 | 1,890 | 3,040 |
| with patches 1 to 4 | 320 | 1,060 | 1,580 |
| with patches 1 to 5 | 250 | 830 | – |
| **by hand, each step pays by itself, `-O2`** | **1.5** | **5.6** | **10.9** |
| by hand, without optimisation | – | 37 | 60 |
| by hand, steps between two choices paid together | 0.5 | 1.5 | 2.6 |

- **We are 280 to 390 times away from the wall, with all five patches about 150.** Without optimisation on both sides it is about 50.
- **So exact prices aren't what is slow.** Eleven million payments, each checked against what is left, take a hundredth of a second.
- The third way pays a whole stretch at once if what is left covers any stretch. If not, one would have to pay step by step there; `graph.c` then only stops and says so. That is the most that counting exactly allows here, INFERENCE.

**What the distance is made of** (INFERENCE). The hand version knows that every number fits in one word, that nothing outlives its use, and where each value goes. Ours asks all that at each step, at run time. No patch to the runtime gets far below 150: that needs a compiler that writes other text, one that proves "this number stays below 2^64" and then keeps it in a plain variable. Such text would need its own piece of the proof.

**Only for small numbers.** For program 16, with numbers of 6,000 digits, nearly all time is multiplying and dividing. There the wall is that of a good library for long numbers. NOT MEASURED.
