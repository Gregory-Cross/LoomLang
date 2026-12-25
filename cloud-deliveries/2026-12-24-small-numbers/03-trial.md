# 3. A small trial compiler, and what the 300 are made of

SOURCE unless marked. [small.py](tools/small.py) (359 lines), [small.h](tools/small.h) (127) and [bounds.py](tools/bounds.py) translate **whole programs by fixed rules**, not one by hand: every program of the shelf that compiles today, with rules, tuples, cases, long numbers and calls of any depth. It isn't meant for use.

**What the text looks like.** A definition is a C function, a last call of itself a jump. A value is one word: a number below 2^63, or the address of a block with a count of its owners. Each step works out its price, asks, pays. There are no tables, cells, tickets or drivers.

**Three ways to treat numbers:** *exact*: every number is a block of digits, nothing is known or tested. *tested*: a small number is a word, each operation tests whether it still is (reason D). *proved*: what `bounds.py` bounds is a plain variable without a test.

## The times

Milliseconds of computing, without the start of the process; least of two rows. The whole table with medians: [times.txt](results/times.txt).

| No list | 08-a | 10-a | 13-a | 16-a | 19-a | 20-42 | 20-a |
|---|---:|---:|---:|---:|---:|---:|---:|
| **today** | 1,940 | 2,270 | 918 | 1,970 | 1,940 | 660 | 2,240 |
| today with the five patches of `bare-time`, `-O2` in the runtime | 625 | 391 | 417 | 505 | 1,050 | 284 | 930 |
| own text, **exact** numbers, `-O0` as today | 56 | 40 | 27 | 58 | 31 | 22 | 69 |
| the same, `-O2` | 34 | 25 | 20 | 57 | 16 | 14 | 45 |
| **tested**, each step pays by itself | 31 | 7.0 | 4.1 | 62 | 18 | 2.0 | 14 |
| **proved**, each step pays by itself | 29 | 7.4 | 3.9 | 68 | 15 | 1.9 | 14 |
| tested, a pass pays at once ([04](04-payments.md)) | 28 | 5.7 | 2.7 | 64 | 11 | 0.86 | 5.5 |
| proved, a pass pays at once | 29 | 6.0 | 2.4 | 58 | 12 | 0.88 | 6.1 |
| by hand (`graph.c`), each step / a stretch at once | | | | | | 2.0 / 0.6 | 6.5 / 1.6 |

The machine is shared: the same program took 7 and 14 ms at different times. Trust no single number by less than a factor of 1.5; the order of the lines is the same in both rows.

## What the 300 are made of

Program 20 on 53 points, factor after factor; in brackets the middle of the seven runs.

| Step | Factor |
|---|---:|
| **Own text in place of the general step of the runtime; the numbers stay as exact as before** | **32** (34) |
| the C compiler may optimise, `-O2` | 1.5 (1.5) |
| a small number is a word, tested at each operation | 3.3 (3.3) |
| **the test is left out because the bound is proved** | **1.0** (1.06) |
| several payments at once | 2.5 (1.5) |

**The supposition of the task is wrong.** `bare-time` inferred that the rest "needs a compiler that proves 'this number stays below 2^64'". It needs one that writes other text. Knowledge about numbers brings a factor of 3 after that, a test at run time gives all of it, and the proof of a bound brings nothing that can be measured.

The same as shares of what falls away, in milliseconds, for 20-a. Today's 2,240 are, by `bare-time`'s profile:

| | Of 2,240 today | Put back into the fast program |
|---|---:|---|
| payments: asking, holding, the event's record | 1,030 | each step pays by itself: +8 |
| owners of values, tuples | 570 | a share taken at each reading: +1.4 |
| numbers | 195 | every number a block: +31 |
| calls, handing over arguments | 180 | no definition written into its caller: +4 |
| prices | 100 | in all rows |
| choices, storage, the rest | 165 | |

**Payments are the largest part today and nearly nothing in themselves.** What is slow isn't that a step pays, but that one general function asks again at each step what is known when the text is written: which operation, which operands, whose cell, is a stop planned here, is a line ready.

## Is it right?

Compared with today's compiled programs: ending, answer, price, number of steps; at a stop also cause, place, visit and missing amount; and no block may be left over.

| | Runs | Different |
|---|---:|---:|
| edition 4's set: 434 starts, each with its allowance and two smaller ones, four forms of the trial | 5,208 | **0** |
| the shelf: 36 starts, five allowances, three forms | 540 | **0** |
| seven long runs, 15 allowances, five forms | 525 | **0** |
| every operation at the edges of words, 2^31 to 2^127, 150 pairs, three forms ([edges.py](tools/edges.py)) | 450 | **0** |

- **Planted:** a price 1 too high (seen in 16 of 20 shelf runs, but in none of a part of edition 4's set that has few sums), a shortage of 1 overlooked (6 and 4 runs), a wrong visit (88), a number from 2^63 on taken for small (2 of 60 pairs, and only by the edge test).
- **Two mistakes of mine were found this way**: a visit counted only on the slow path, and rules that shared one count. The second one only showed at random stops of a long run.
- "Today's program" is the judge, not the evaluator; `short-run` compared those two.

## What it doesn't do

- **It leaves out what today's runtime checks about itself**: seven tests at each use of a value, the counts of living values, the ready line for a refusal of storage. A part of the 32 is the price of that care. INFERENCE: these tests catch a wrong *general* function. In own text most have no counterpart, since there are no tickets to mix up.
- Not taken: planned stops (223 starts), one site written twice as both operands (20). Not tried: lack of storage, Windows, the pinned compiler.
- The text is large: 34 to 575 KB for the long runs, compiled in 1 to 49 s at `-O2` (program 10 the slowest). My first rule for writing small definitions into their callers made gcc run for minutes; the limit of 60 sites is a placeholder.
- Long numbers are worked by GMP, a foreign library. For 10-a and 16-a that, and not the text, is most of the gain.
- Each program was compiled for one start: the bounds, and in the tested form only the names of the choices and constants, come from it.
