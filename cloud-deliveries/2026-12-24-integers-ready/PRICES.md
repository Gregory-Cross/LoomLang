# Prices beside those of edition 4

**PROPOSED.** Work of one operation, without reading its operands. "Digits" are binary, the width of the place. Made by [prices.py](model/prices.py) from the model, whose old rows agree with every payment in the 630 runs of edition 4's set. Construction is in every row the digits of the result, 2 for a comparison, 3 more for a division. The last column has the prices of the draft, SOURCE `dot/0632`, its `model.py`.

| Operation | digits | edition 4 | 0 or more, both | left negative | right negative | both negative | the draft, both 0 or more |
|---|---:|---:|---:|---:|---:|---:|---:|
| `add` | 3 | 38 | 38 | 38 | 38 | 38 | 77 |
| `add` | 100 | 539 | 539 | 539 | 539 | 539 | 788 |
| `add` | 1000 | 5,051 | 5,051 | 5,051 | 5,051 | 5,051 | 7,112 |
| `sub` | 3 | 37 | 37 | 38 | 38 | 38 | – |
| `sub` | 100 | 538 | 538 | 539 | 539 | 539 | – |
| `sub` | 1000 | 5,050 | 5,050 | 5,051 | 5,051 | 5,051 | – |
| `minus` | 3 | – | 38 | 38 | 38 | 38 | 77 |
| `minus` | 100 | – | 539 | 539 | 539 | 539 | 788 |
| `minus` | 1000 | – | 5,051 | 5,051 | 5,051 | 5,051 | 7,112 |
| `mul` | 3 | 79 | 79 | 82 | 82 | 89 | 90 |
| `mul` | 100 | 11,072 | 11,072 | 11,172 | 11,172 | 11,276 | 11,083 |
| `mul` | 1000 | 1,010,096 | 1,010,096 | 1,011,096 | 1,011,096 | 1,012,100 | 1,010,107 |
| `compare` | 3 | 36 | 36 | 30 | 30 | 36 | 39 |
| `compare` | 100 | 440 | 440 | 240 | 240 | 440 | 443 |
| `compare` | 1000 | 4,052 | 4,052 | 2,052 | 2,052 | 4,052 | 4,055 |
| `divmod` | 3 | 77 | 77 | 77 | 78 | 82 | 174 |
| `divmod` | 100 | 885 | 885 | 885 | 886 | 890 | 42,498 |
| `divmod` | 1000 | 8,109 | 8,109 | 8,109 | 8,110 | 8,114 | 4,024,122 |
| `divmod`, long by half as long | 6, 3 | 104 | 104 | 104 | 108 | 112 | 249 |
| `divmod`, long by half as long | 200, 100 | 11,493 | 11,493 | 11,493 | 11,594 | 11,598 | 83,806 |
| `divmod`, long by half as long | 1,000, 500 | 257,109 | 257,109 | 257,109 | 257,610 | 257,614 | 2,018,622 |
| `divmod`, short by long | 1, 3 | 46 | 46 | 56 | 46 | 56 | 116 |
| `divmod`, short by long | 1, 100 | 175 | 175 | 573 | 175 | 573 | 1,603 |
| `divmod`, short by long | 1, 1,000 | 1,099 | 1,099 | 5,097 | 1,099 | 5,097 | 15,127 |
| `and` | 3 | 33 | 33 | 33 | 33 | 33 | 107 |
| `and` | 100 | 437 | 437 | 437 | 437 | 437 | 1,497 |
| `and` | 1000 | 4,049 | 4,049 | 4,049 | 4,049 | 4,049 | 14,121 |
| `or` | 3 | 33 | 33 | 33 | 33 | 33 | 107 |
| `or` | 100 | 437 | 437 | 437 | 437 | 437 | 1,497 |
| `or` | 1000 | 4,049 | 4,049 | 4,049 | 4,049 | 4,049 | 14,121 |
| `xor` | 3 | 33 | 33 | 33 | 33 | 33 | 107 |
| `xor` | 100 | 437 | 437 | 437 | 437 | 437 | 1,497 |
| `xor` | 1000 | 4,049 | 4,049 | 4,049 | 4,049 | 4,049 | 14,121 |
| `shl` by 5 places | 3 | 49 | 49 | 49 | – | – | 56 |
| `shl` by 5 places | 100, 3 | 352 | 352 | 352 | – | – | 359 |
| `shl` by 5 places | 1,000, 3 | 3,064 | 3,064 | 3,064 | – | – | 3,071 |
| `shr` by 2 places | 3, 2 | 25 | 25 | 25 | – | – | 50 |
| `shr` by 2 places | 100, 2 | 332 | 332 | 332 | – | – | 745 |
| `shr` by 2 places | 1,000, 2 | 3,044 | 3,044 | 3,044 | – | – | 7,057 |

**With two numbers from 0 on nothing costs more than today.** `minus` is new; it costs 1 more than `sub` on operands of equal length, because its result can be one digit longer.

**Where a number below 0 costs more, and why**

| Where | More | Reason |
|---|---|---|
| `mul` with one factor below 0 | the length of the other factor: 100 of 11,072 | \|x\| is x′+1, so the other factor is added once more |
| `mul` with both | a+b+4: 204 of 11,072 at 100 digits | both are added once more, and the result can be one digit longer |
| `divmod`, divisor below 0 | the length of the quotient, and at most 5 besides when both are | the quotient changes its sign: one sweep over its digits |
| `divmod`, −1 by a long number | 573 for 175 at 100 digits; 5,097 for 1,099 at 1,000 | the remainder is as long as the *divisor*: −1 = (−1)·y + (y−1). For 1 by y it is 1. In a formula: about 5b in place of b |
| `compare` | never more; half, if the marks differ | the headers decide |

The draft's 42,498 came from one round for each digit of the *dividend* and four sweeps a round. Here, as in edition 4, there is one round for each digit of the *quotient* and one sweep.

**Against a sum written in Loom itself.** The reading of the draft measured the sum with signs of our program 12, call and reads included: 43 for 3 + 4, 69 for 3 − 4, 647 for two numbers of 100 digits (SOURCE: `next-editions`, `integers/today.txt`). Here `add` costs 33, 29 and 539, and 2 more to read its two operands. So integers buy short programs and cheaper ones.

**What a refusal says.** The table of possible constructions in PAGE, section 3, is as narrow as edition 4's but for single numbers inside or at the end of an interval.

The steps behind each price: [STEPS.md](STEPS.md).
