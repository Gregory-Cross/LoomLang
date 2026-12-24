# 6 · Numbers and examples

**All right.** [checks/numbers12.py](checks/numbers12.py) works out each number from table E4-b as I read it: 28 statements, 1,551 comparisons. No price is taken from the evaluator. In it are

- the five prices in E4-b, the eight of WORDS.md, the two of the examples in DIVISION-PRICE.md and E4-i;
- the comparison of a product with two passes (1 more, the same, less), widths 1 to 39;
- every number of S occurs and no other, all widths 1 to 6, with the one exception 7 at a = 3, b = 2;
- the schedule of a division carried out digit by digit for dividends below 260 and divisors below 70: q, r, both widths, the range of the buffer, and the count N;
- both example records byte for byte against the evaluator, 1 shifted by 4 at W = 1 and 2, and the five digests of the table of files.

[checks/sweep.py](checks/sweep.py) then holds the same formulas against the evaluator: 504 pairs of operands for the seven operations, the exact pair, one less of each, and S, D and their members at three values of C. No difference.

Seen to fail: a price changed on a copy of the page; a changed number in the example line; a wrong step count of `mul`; a wrong S of `xor`.
