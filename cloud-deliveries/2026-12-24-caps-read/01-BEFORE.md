# My own caps, before I opened a delivery

Written from the three programs and the price table ([SHEET.md](https://github.com/Gregory-Cross/LoomLang/blob/main/docs/start/SHEET.md)) alone. At this commit none of `dot/0684`, `dot/0687`, `dot/0695` had been fetched. INFERENCE throughout: worked out by hand, tried, **not proved**. The complete formulas: [checks/mine.py](checks/mine.py).

`bits(n)` is the number of binary digits, `q(w) = bits(w+1) + 2`. An operation on two numbers of at most w digits costs at most 4w + 4 + 4q(w) to compare, 5w + 3 + 4q(w) to add, 4w + 1 + 4q(w) for `and`, `or`, `xor`; a product of x by y digits costs xy + 5(x + y) + 8·bits(2(x + y + 2)).

## 23, refutation

What a user reads off: **m** conditions, **s** steps, **R** references counted over all steps, **v** the greatest number of a variable, **g** the digits of the largest of m + s + 1, a reference, and the longest list of references plus 2. Q = q(v), P = q(g).

- work ≤ 86 + m·(5v + 8Q + 6g + 8P + 73) + R·(31v + 40Q + 10g + 8P + 81) + (s + 1)·(5v + 8Q + 7g + 4P + 52)
- construction ≤ 6 + m·(v + g + 8) + R·(7v + g + 8) + (s + 1)·(v + g + 4)

Each reference is read once at most, whether the evidence is right or wrong, so there is no worse case hidden. Largest part: 31v for each reference, because every mask is as long as the greatest variable, however few variables stand in it.

## 10, Pell, the program of edition 4

**n** rows, **D** digits of the largest number among d, a0 and the rows, **Z** = bits(a0) + the sum of bits(a + 1) over the rows, X the digits of the larger of x and y.

- work ≈ 4Z² (the last step, when n is odd: p², p² again, pq, pq again) + 2Z·(the sum of the digits of all a) + n·(6D² + about 200D + about 700)
- construction ≈ (4n + 14)·Z + n·(16D + 60)

Why Z: the next p is a·p + p′, at most (a + 1)·p. A row that isn't right stops the loop, so wrong evidence costs less. For right evidence of even length, Z is near the digits of x; of odd length, near half of them.

## 25, never negative

`run.py` adds h (a bound for the exponents) and s (digits of the sum of all coefficients). With n variables, t = 2h − 1, **S = s·(tⁿ − 1)** is the farthest that a coefficient is moved. H ≈ S/2 + c is the length of one square's polynomial as a number, c the digits of its coefficient sum.

- work ≈ 3H² for each square + about 25·S for each term of the polynomial + about 13·S for each term of a square + about 60H for each square
- construction ≈ 4S for each term of the polynomial, 2S for each term of a square, about 20H for each square

tⁿ is what decides: one variable more multiplies S by t and the price by up to t².

## Tried

With my own price meter ([checks/price.py](checks/price.py)), which gives the prices of all nine inputs on the shelf exactly:

| Program | Inputs | Below the price | Closest, work | Closest, construction |
|---|---|---|---|---|
| 10 | 669, right and wrong | 0 | 1.42 times | 1.73 |
| 23 | 633, right and wrong | 0 | 1.15 | 1.16 |
| 25 | 503, right and wrong | 0 | 1.18 | 1.65 |

On the shelf's own inputs my caps are 1.4 to 5 times the price, for right evidence at most 3.3.

What I expect of a proved cap: it needs v (or 2^v) in 23, tⁿ in 25, and Z or the digits of x in 10. If it is written with a depth or a number of steps times one price for the dearest step, it will be far higher.
