# The caps, tried

SOURCE: [results](results), the evaluator of edition 4 built here with `linux-quickstart.py`.

**The same once more on the main of 2026-12-25, with the evaluator built there: every line of the results is the same.**

**60 inputs each, right, wrong, tiny and large, and the 20 closest out of a search of up to 4000, at exactly the cap: 240 of 240 returned the right answer and paid the forecast price.** With the price less 1, in work or in construction, all 480 runs stopped: so the test can fail.

| Cap divided by the price, work | 10 | 23 | 25 |
|---|---|---|---|
| **delivered**: least, middle, most on the 60 | 6.9, 160, 76 million | 2.1, 19, 222 | 3.4, 162, 2358 |
| delivered, not allowed by `run.py` (above 10⁹) | 12 of 60 | 0 | 5 of 60 |
| **as patched**: least, middle, most on the 60 | 2.2, 4.8, 380 | the same as delivered | 1.4, 3.4, 34 |
| as patched, on the 20 closest | 2.2 to 3.3 | 1.9 to 2.0 | 1.3 to 1.6 |
| my cap by hand, least on the 60 | 1.4 | 1.2 | 1.35 |

The 20 closest are those of 4000 questions. In a longer search for 25, over 25,000 questions, by the price meter alone, the closest was 1.09 times the price in work, still above it.

The large factors as patched belong to wrong evidence that is refused at once: the cap must pay for all of it.

On the shelf's own questions:

| | Pays | Delivered | Patched |
|---|---|---|---|
| 10, d = 2 | 2355 | 16,130 (6.8 times) | 5735 (2.4) |
| 10, d = 109 | 31,877 | 279,416,868 (8766) | 107,563 (3.4) |
| 23, the map | 63,368 | 170,859 (2.7) | 170,859 |
| 23, six people | 63,984 | 210,188 (3.3) | 210,188 |
| 25, a² + b² + c² | 34,285 | 7,397,739 (216) | 130,306 (3.8) |
| 25, Motzkin | 252,843 | 80,413,219 (318) | 873,310 (3.5) |

## Where my numbers and theirs differ, and why

- **10.** Theirs gives every number the width 2(L + 1)(B + 1) + 4, with B the longest number of all, x and y included, and L rows. So L enters three times and the digits of x twice. Mine follows the product of all a + 1, which bounds p and q and is hardly longer than x.
- **23.** The same count of loops. Mine is 1.6 to 1.7 times lower, since I let a small number, such as a step's place, pay less than a long mask.
- **25.** Theirs takes one width for all, 2E and more. So each exponent and each term pays for a product of two numbers of full length, where the program multiplies numbers of a few digits. And in a square the numbers are only half as long as they allow.

## The tighter ones

Both proofs were short, because the deliveries prove exact prices for one turn and only then bound them.

- **10**, `PellCap.capped`: each row has its own width, the digits of the product so far; a product has a short and a long side. The loop's proof of 1368 lines stays, with one line more at each product.
- **25**, `SquaresCap.capped`: three widths, for small numbers, for one square, for the sums. New lemma: exponents below h make a number below half of tⁿ.
- **23** stays as delivered; only the statement is new. Its largest part, 54 times the greatest variable for each reference, is the price of nine operations on masks, and the closest runs pay half of the cap.

`checks/proved.py`, `run.py --cap` and Lean's own evaluation of `cap` agree on 360 questions; with one number changed the comparison says so.
