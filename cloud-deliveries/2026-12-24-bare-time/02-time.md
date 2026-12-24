# Where the time goes

SOURCE unless marked. Linux, 4 virtual processors at 2.1 GHz, gcc 13.3 and clang 18.1. Tree: main at `9100b7f1`, the ten patches of `last-form`, patch 1 of `short-run` (a program that writes a note and no record). Usual options: `-O0 -fno-inline -fno-lto`. **The machine is shared and unsteady: single times jump by 20 per cent and more.** So medians stand beside the least time, and builds ran in turn.

## The six programs

| | Input | Paid steps | Seconds, gcc |
|---|---|---:|---:|
| 08-a, 08-b | certificate that a prime of 22 or 28 digits is one | 4,974,973; 9,175,582 | 1.5; 3.1 |
| 10-a, 10-b | least solution of x² − d·y² = 1, d = 5,000,134 and 10,000,036, x of 1,585 and 2,504 digits | 3,098,008; 5,050,568 | 1.9; 4.1 |
| 13-a, 13-b | code of 11 rows of 42 places, 12 of 22 | 3,426,715; 3,707,810 | 0.8; 0.8 to 1.2 |
| 16-a, 16-b | 5·2^5947+1 and 9·2^7967+1 are prime (edition 4) | 172,699; 231,308 | 1.6; 3.5 to 6 |
| 19-a, 19-b | primes below 30,000 and 45,000, the program for edition 3 | 6,013,982; 10,628,591 | 1.7 to 2.4; 3.0 |
| 20-a, 20-b | the graphs of Paley on 53 and 61 points have no 6 points all joined or all apart (edition 4) | 6,449,984; 11,108,050 | 2.1; 3.5 |

- **Program 13 stays under a second.** A program reads at most 100,000 entries of an input, and these are near that.
- 16, 19 and 20 aren't on main yet; they come from `after-the-freeze` and `ramsey-compiled`. In 10 and 16 the numbers are longer than `examples/run.py` lets in (4,096 binary digits); that bound is `run.py`'s own.
- The allowance is the next power of ten above the price. Its length costs time, see below.

## Starting

The same starts with 0 work allowed: the program reads all, checks all and stops at the entry. Least of 15 ([begin.txt](results/begin.txt)).

| Input | Milliseconds |
|---|---:|
| 7 to 13 KB (16, 19, 20) | 1 to 3 |
| 37 to 39 KB (08) | 6 |
| 380 to 830 KB (10, 13) | 10 to 18 |

At most 2.5 % of these runs. For small inputs, starting is all there is.

## Running, by part

`perf`, about 2,000 samples a second, each function sorted once ([sort.py](tools/sort.py), whole table in [profile-before.txt](results/profile-before.txt)). Per cent of the run.

| Part | My guess | 08 | 10 | 13 | 16 | 19 | 20 | **Mean of 12** |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| **arithmetic on the numbers** | 7 | 27 | 60 | 4 | 96 | 0 | 9 | **33** |
| **holding, paying** | 30 | 25 | 13 | 33 | 1 | 26 | 37 | **23** |
| **values and their owners** | 17 | 23 | 13 | 31 | 1 | 34 | 25 | **21** |
| **comparing with what is left** | 18 | 10 | 5 | 11 | 0 | 10 | 10 | **8** |
| handing over arguments | 7 | 6 | 3 | 9 | 0 | 13 | 8 | 7 |
| choosing rules and arms | 2 | 3 | 2 | 4 | 0 | 13 | 3 | 4 |
| asking for storage | 9 | 3 | 2 | 2 | 0 | 2 | 3 | 2 |
| working out prices | 8 | 1 | 1 | 1 | 0 | 0 | 4 | 1 |
| the rest | 2 | 1 | 1 | 4 | 0 | 2 | 2 | 2 |

**How well did I guess?** Paying, owners and arguments about right. Three were wrong:

1. **Numbers: 33 instead of 7.** The runtime finds the width of a sum digit by digit, with a call for each. With the longer numbers of program 10 that is most of the run.
2. **Storage: 2 instead of 9.** Asking for memory is cheap. No reason to do anything about it.
3. **Prices: 1 instead of 8.** The formulas cost nearly nothing. What costs is everything around them.

Of my five expectations one was right (3). The allowance is the largest useless thing only where numbers are small (1), names cost 2 % (2), the wall is farther off than 20 to 50 times (4), and `-O2` brings more than 2.5 times for some (5).

**One paid step costs about 2,500 machine instructions** and 0.2 to 0.35 millionths of a second, in programs whose numbers are small (counted by valgrind on small inputs of 08, 10 and 13). By hand it is about one billionth ([05](05-wall.md)).

**A thing nobody would guess from the C text:** `line x={0};` or `*t=(ticket){…}` clears a small structure. gcc without optimisation does that with one slow instruction: 13 billionths of a second for a ticket, where `memset` needs 2. In programs 13, 19 and 20 that alone is 6 to 12 % of the run ([zeros.py](tools/zeros.py)). clang doesn't do it.
