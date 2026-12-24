# What the deliveries' statements say, unfolded, beside mine

[01-BEFORE.md](01-BEFORE.md) was committed first. SOURCE unless marked. The question for each: is the allowance a number that a person can work out, or a function as long as the run?

## A (0620)

**Program 03, `covers_sum`.** For every number n and every allowance that covers
W = 3 + (n + 1)(14D + 15 + 12 · bits(4D + 4)), C = (n + 1)(2D + 2), D = bits(n(n + 1) + 2),
there is exactly one run without interruption, it returns 1 + … + n, and it pays the exact price. **A number that a person can work out.** The same shape as mine. The difference: D is the length of twice the sum, so about 2L, and it stands in every place, also where only n is meant.

| n | exact | 0620 | mine |
|---:|---:|---:|---:|
| 3 | 276 / 18 | 527 / 40 | 351 / 26 |
| 2000 | 433,743 / 61,036 | 814,410 / 92,046 | 514,030 / 70,002 |
| 1,000,000 | 352,545,701 / 57,419,984 | 671,000,674 / 82,000,082 | 383,000,030 / 62,000,002 |

Two faults of form. It imports `Proved03` of delivery 0617, which no series has, so it can't be installed. And it speaks of edition 4, while the shelf's 03 runs in edition 3. I proved my formula on edition 3's own program, `First03`; `Behaves.carry` takes it to edition 4.

**Program 14, `tableReturnsForCoveringGrant`.** d levels, u changes, r reads, b ≥ 1 digits at most in each number written, L = bits(d), A = b + bits(r):
W = 51 + d(9L + 24 + 8 bits(4L + 4)) + u(34d + 22 + b) + r(19 + 8d + 5A + 4 bits(4A + 4)), C = 2 + d(7 + L) + u(5d + 2) + rA.
**A number that a person can work out**, and term by term mine; mine took the digits of the largest sum, S, as given, theirs derives them as b + bits(r), which is better for a user.

| | exact | 0620 | mine |
|---|---:|---:|---:|
| 4 places, 3 and 3 | 478 / 43 | 527 / 49 | 497 / 43 |
| 16 places, 16 and 16 | 3174 / 339 | 3655 / 404 | 3439 / 356 |

**`PolyRem620`** bounds one definition inside program 12, not the program. No user can do anything with it.

**An error in the table and in `grant.py`.** For program 08 of edition 4 they add 1 work, "the exact bound in the joined e4/05 patch": 14302 for n = 7. The theorem says 14301 (`bound7`; README of `E4-shelf`). 14302 stands in that patch only in `checks/check.py`, as a **planted fault**. INFERENCE: the delivery read the fault as the theorem. Harmless here, since it is too much, but that is luck.

## B (0623)

**Program 18, `raw_returns`.** For every value x a run returns, and with exactly the price `rawPrice x`. Unfolded, `rawPrice x` is `seek (trial program x)`: go through the program for 1, 2, 4, 8 … steps, add up the prices, until it ends. **That is a function as long as the run**; it is the run without its record. The theorem says nothing about sorting networks that isn't true of every program that returns. As a tool it is good: it prices 17 wires, 423,578,182 / 46,171,329, in a moment where the evaluator was cut off after 60 s.

**Program 19, `whole`, `whole_prime`, `every_covering_grant`.** The exact price as a sum over the turns of the sieve. It is a real formula, about this program, and proved; but its terms contain the long numbers themselves, so whoever adds it up has sieved. **Also as long as the run.** The delivery says so itself: a short formula within three times the price is "OPEN".

**Both short formulas are now proved** (new in this delivery, `Network.enough` and `CountPrice.enough`):

- 18, n wires, s comparators: W = 2^n(30n + s(2n + 9) + 30) + (n + s + 2)(480n + 25 bits(s) + 600), C = 2^n(8n + 3s + 7) + (n + s + 2)(30n + 2 bits(s) + 45).
- 19, r² ≥ N, q primes below r, L = bits(N), T = (L + 3)²(r + q + L + 1) + r²: W = N(r + 43q + 46L + 24) + 30T, C = N(12q + 12L + 6) + 2T.

| | exact, work | proved now | mine, before |
|---|---:|---:|---:|
| 18: 4 wires, 5 | 12,110 | 32,305 | 21,458 |
| 18: 8 wires, 19 | 176,876 | 323,105 | 263,182 |
| 18: 12 wires, 42 | 4,766,301 | 7,639,056 | 7,094,428 |
| 19: N = 30 | 10,984 | 41,550 | 24,080 |
| 19: N = 300 | 175,020 | 388,020 | 296,700 |
| 19: N = 4000 | 3,403,024 | 6,420,130 | 6,448,000 |
| 19: N = 1,000,000 | 5,799,332,417 | 9,216,869,430 | "4 to 9 thousand million" |

**My own formula for 18 is not a theorem.** It has no bits(s), and the counter of the comparators grows with s: for one more digit of s each comparator costs a little more. No test up to 12 wires shows that; the proof did. INFERENCE from the prices, no counterexample computed.

## The primes below one million: how sure?

| What | Result |
|---|---|
| The exact price is the sum over the turns, for every N | proved (`whole_prime`), rebuilt here |
| The sum for N = 1,000,000: `price.py` of the delivery | 5,799,332,417 / 1,384,667,438 |
| The same, computed by Lean from the proved definition itself (`#eval`) | the same, and 78498 primes |
| The same, by `examples/allow.py --count`, which reads the program's file and knows no formula | the same |
| The evaluator, with exactly the computed allowance | right to the unit for 300, 4000, 10,000 (13 s), 30,000 (152 s) and 100,000 (1748 s) |
| The evaluator at 1,000,000 | **NOT RUN.** From 30,000 to 100,000 the time grew 11.5-fold, about as the square of N; at that rate a million takes about two days |

So as a number of the written rules it is as good as certain. What it rests on beyond 100,000: that Lean's compiled arithmetic is right (`#eval` isn't the kernel), and, for a real run, that the evaluator goes on following the rules with numbers of a million digits. That is tested up to where the runs reach, not proved.
