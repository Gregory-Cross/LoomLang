# Reading of study 0395, integers with a sign: PASS WITH NITS

Every answer and every price I ran is right. The nits are one half-wrong sentence, one advantage credited to the wrong cause, and two division quotes far higher than they need be. SOURCE = read in the files or measured here on the built evaluators; INFERENCE; PROPOSED.

**1. Division table.** SOURCE: my table (OWN-TABLE.md) was written before I opened the study. LAWS.md lines 5-11 agree with it in every row.

**The owner's rule.** SOURCE: -7/0 gives (0, -7), a negative remainder, in both libraries. That clashes with "never negative" taken word for word. The study says so (LAWS.md line 12, DESIGNER-PAGES.md line 12) and follows the zero rule. INFERENCE: this is the only reading that keeps a = b*q + r, because b = 0 forces r = a. PROPOSED: the owner need not choose again, but one confirming sentence belongs in the rule: "The remainder is never negative when the divisor is not zero; a/0 is (0, a), sign included." The remainder is therefore a signed integer, not a natural.

**2. One form.** SOURCE (values.txt): 0 differences in all public operations: add, sub, mul, cmp, gcd (301 pairs each), neg, size, fromnat, power, check (600, of which 480 wrong certificates), and the fractions with solve, inverse, both checks and the harmonic sum. The printed value was compared, so a second form would show. INFERENCE: a second zero cannot be written, since zrow.1(0) is -1. Malformed input (278 cases) gives option.0, `check` gives 0, fractions give qout.2; none stops the run or passes as a number.

**3. Division and prices on a4-pair.** SOURCE: 1041 divisions in each library, 0 differences: widths 31 to 33 and 63 to 65 on the borders, exact, one off exact, equal, opposite, zero divisor, random to 256 digits. Prices (prices.txt): all 144 cells of the width table in both columns, the old one on the E3 evaluator, are exact. Widths 32 to 128 were only modelled in the study. -7/3 is 438 and 339, the 128-digit product 34553. Six grid totals, four powers, three checker runs and the recursion for power agree too.

**4. What the sign costs** (cost.txt; work W, construction C; 64 digits in the file; bare = the natural operation on the same magnitudes, same envelope; range over the four sign cases):

| | bare W | extra W | of it form checks | conversion and other arithmetic | calls + reads | forming, field reads | extra C |
|---|---:|---:|---:|---:|---:|---:|---:|
| add, 3 digits | 49 | 125-191 | 114 | 0-62 | 5-11 | 3-6 | 9-14 |
| add, 128 | 694 | 540-1646 | 404 | 0-1102 | 5-11 | 129-131 | 10-139 |
| mul, 3 | 93 | 130-240 | 114 | 0-103 | 8-15 | 8 | 10-21 |
| mul, 128 | 33883 | 670-2465 | 404 | 0-1788 | 8-15 | 258 | 10-396 |
| div 3/2 | 111 | 238-360 | 113 | 71-187 | 24-29 | 29-31 | 22-31 |
| div 128/65 | 26211 | 1069-2046 | 337 | 554-1522 | 24-33 | 154 | 84-280 |

INFERENCE: calls and reads hardly matter. Checking the form costs most for small numbers; for wide numbers of mixed or negative sign, conversion does. The division column also holds a product by weight one.

**A built-in form** (quote.txt). INFERENCE: with the natural work it still needs, plus the study's 6, 8 or 10 steps, positive pairs go from 163 to 44 (add), 212 to 90 (mul) and 338 to 110 (div) at 3 digits, and at 128 digits from 1223 to 689, 34542 to 33880 and 27269 to 26210 (envelope taken off). So it saves about half to three quarters for small numbers, 23 to 44 % for wide sums, and 2 to 5 % for wide products and quotients.
**Is the quote ever too low?** SOURCE: no, in 79 881 pairs for each of add, mul and div, for both quotes, measured against the natural rows on the real digits (smallest slack 2). No built-in exists, so whether 6, 8 or 10 steps cover its header work is open.

## Nits (patches included; `git apply --check` passes)
1. **LAWS.md line 12**: "b=0 is stipulated, not forced by identity". Only q = 0 is stipulated; r = a is forced. Smallest example: -1/0.
2. **DESIGNER-PAGES.md line 8, PRICE-COMPARISON.md last line**: the offset division is not cheaper everywhere, and most of its gain is not the offset. Of the 99 saved on -7/3, 69 come from dropping `ladder`'s product by one (438, 369 with a bare divmod, 339). It is dearer for -1/2097153 (576 against 572), for -1/(2^128-1) (1920 against 1480) and for -b/b at 128 digits (3743 against 3200). In 150 random wide pairs with a < 0 < b it was never dearer, and the study left "everywhere" open.
3. **DESIGNER-PAGES.md line 18** (builtin.py `dw`): the division quote reserves for every narrower divisor, but |b| has the payload's width or one digit more. At 128 by 128 digits it asks 100452 where 1890 is needed and the library pays 2820. The study admits such cases without the cure. PROPOSED: the larger of the two rows; 1900 here, never too low in the same pairs.
4. **DESIGNER-PAGES.md line 4**: `2h²·(3h+7)` in Wdiv has one factor h too many, so the quote is cubic for a quadratic operation: 13 124 140 at 128 digits. With `2h·(3h+7)` it is 112 684 and still never too low.

Remarks, no patch. OFFSET-LIBRARY.json: for a negative divisor it computes v+1 and then takes 1 off again; handing on v saves 28 on -7/-3 (372 to 344) and 552 at 128 digits (4151 to 3599). `main` in both files still calls the old `div` and has no command for gcd, power or div_offset.

## Checks and limits
Each script catches its planted faults (lines PLANT in the .txt files).
NOT RUN: the author's scripts; the second evaluator e4.mjs; the library's `main` dispatcher; small grants and refusals; the five web sources; the grid totals for add, sub, mul, cmp, div, gcd, neg, size, power and check; the two non-empty matrix runs.
To repeat: set S to the scratch folder; `python3 -B values.py div|ops|frac|bad|plant`, `prices.py table|totals`, `extra.py`, `cost.py sign|offset`, `quote.py`.
