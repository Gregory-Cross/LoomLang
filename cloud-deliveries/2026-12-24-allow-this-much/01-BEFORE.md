# Before opening a proof: what a user needs

Written 2026-12-24T17:06Z, before any file of the three deliveries was opened. I had read the programs, the sheet of prices and the programs' pages on the shelf. INFERENCE unless marked: worked out by hand from the price list. The prices marked SOURCE stand on the shelf's pages.

**What a user needs:** a formula in sizes that are seen at a glance (the number, how many digits, how many wires), with a few multiplications in it. A sum over all steps, or a function that has to walk through the run, isn't an answer: whoever can evaluate it could have run the program. The theorem must say *enough*: with this allowance, or more, the run returns, and isn't stopped. The exact price is worth more to a mathematician, less to a visitor, unless it is as short.

bits(n) is the number of binary digits, bits(0) = 1.

## A. Program 03, the sum 1 + … + n

One turn for n > 0, with a = bits(n) and b = bits(n(n − 1)/2): names, literals and the call 6; the comparison with 0; n − 1; the addition.

| n | exact, by hand: work / construction |
|---:|---|
| 0 | 1 + 2 + 2 + 24 + 1 = 30 / 2 (SOURCE: the same) |
| 1 | 30 + (6 + 24 + 23 + 24) = 107 / 6 |
| 3 | 107 + (6 + 23 + 27 + 28) + (6 + 23 + 27 + 29) = 276 / 18 (SOURCE: the same) |

**Statement wanted.** For n > 0 with L digits, W = 30 + n · (14L + 19 + 12 · bits(6L + 4)) and C = 2 + n · (3L + 2) are enough.
Why: the comparison costs at most L + 7 + 4 bits(2L + 6), the subtraction 4L + 3 + 4 bits(2L + 6), the addition, whose second number has at most 2L digits, 9L + 3 + 4 bits(6L + 4).

| n | allow W / C |
|---:|---|
| 3 | 351 / 26 |
| 2000 (L = 11) | 30 + 2000 · 257 = 514,030 / 70,002 |
| 1,000,000 (L = 20) | 30 + 1,000,000 · (280 + 19 + 84) = 383,000,030 / 62,000,002 |

## A. Program 14, the table

L levels (4^L places are enough), m changes, r reads; every number written, and every sum on the way, has at most S digits; l = bits(L). A change costs exactly 34L + 22 + digits of the number, construction 5L + 2. A read costs at most 16 + 8L and an addition.

**Statement wanted.**
W = 51 + L(28 + 5l + 8 bits(2l + 6)) + m(34L + S + 22) + r(8L + 5S + 19 + 4 bits(4S + 4)),
C = 2 + L(7 + l) + m(5L + 2) + rS.

| Size | allow W / C | paid (SOURCE) |
|---|---|---|
| 4 places, 3 changes, 3 reads, S = 4 | 497 / 43 | 478 / 43. By hand exactly: 22 + 92 + 178 + 184 + 2 = 478 |
| 16 places, 16 and 16, S = 9 | 3439 / 356 | 3174 / 339 |
| 1024 places, 1024 and 1024, S = 20 | 409,002 / 48,180 | 371,413 for some such input |

## B. Program 18, the sorting network

n wires, s comparators [i,j]. **Every wire's long number has exactly 2^n digits, always:** the input of ones only stays as it is, so the highest digit is 1 on every wire. So the main part of the price depends on n and the comparators alone, not on what the network does.

Per comparator 8 · 2^n for `and` and `or`, and (i + 1) + (j + 1) times 2^n for writing the two chains of wires anew: a tuple pays for the digits of the numbers in it. The columns cost about 14n · 2^n, the tuples of `build` n · 2^n, the search for bad places at most 12(n − 1) · 2^n.

**Statement wanted.** With 2^n as the only large factor:
W = 2^n · (27n + s(2n + 8)) + 400ns + 450s + 200n² + 1000n + 1000.
The first part is derived, the small terms are a guess to be corrected by the proof (PROPOSED).

| n, s | allow W | paid (SOURCE) |
|---|---:|---:|
| 4, 5 | 16 · 188 + 18,450 = 21,458 | 12,110 |
| 8, 19 | 256 · 672 + 91,150 = 263,182 | 176,876 |
| 12, 42 | 4096 · 1668 + 262,300 = 7,094,428 | 4,766,301 |

A sharper main part, with the comparators themselves: 2^n · (27n − 25 + Σ(i + j + 10)).

## B. Program 19, the primes below N

r = ⌈√N⌉, q = primes up to r, b = bits(N). Each p up to r is tested once against the long number: about N. Each prime strikes: at most about 45N. The count at the end has about b rounds of about 45N.

**Statement wanted** (PROPOSED, constants rounded up): W = N(r + 50q + 50b) + r(150 + 200b) + 200b².

| N | allow W | paid (SOURCE) |
|---:|---:|---:|
| 30 | 12,180 + 6 · 1150 + 5000 = 24,080 | 10,984 |
| 300 | 245,400 + 51,300 = 296,700 | 175,020 |
| 4000 | 6,256,000 + 192,000 = 6,448,000 | 3,403,024 |

**A guess for one million, before I see theirs:** 1,000,000 · (1000 + 168 · x + 20 · 45) with x between 14 and 40, so between 4 and 9 thousand million work. If the delivery's number lies outside, one of us is wrong.
