# Before opening the draft

PROPOSED. Written after reading AGENTS.md, DESIGN §15 and §16, DECISIONS and the pages of editions 3 and 4, and before opening `dot/0632` or the reading of it (`next-editions/integers`, `owner/INTEGERS.md`). The task itself had told me four findings of that reading.

**Words.** The *row mark* of a number is 0 for 0, 1, 2, … and 1 for −1, −2, −3, …. Its *place* n is its position in that row, counted from 0. So the number is n or −1−n. Its *width* is bits(n), the count of binary digits of the place.

## How I would do it

1. **One kind of number.** A natural is an integer with row mark 0. Lean's own integers have just these two rows.
2. **Nothing old changes.** `sub` stays max(x−y, 0). One new operation, `minus`, gives x−y. No old operation makes a negative number from naturals. So an old program under the new profile keeps every result, every price and every line but the profile's name.
3. **The mark stands in the header,** beside kind, width and zero mark, and is free to read like them. A number costs the digits of its place.
4. **Prices follow from one fact: turning every digit over sends n to −1−n.** A column of a sum can turn a digit over while it reads it. So a sum costs the same with any marks. In a division with a negative dividend the last sweep turns the remainder over: the same count of steps. Only a negative divisor costs more: one sweep over the quotient. A product with a negative factor needs one more row of additions.
5. **Digits of a negative number** go on for ever with 1. Then `and`, `or`, `xor` work digit by digit, and the result's mark is the operation on the two marks.
6. **Remainder:** 0 ≤ r < |y| for every y ≠ 0, with x = yq + r.
7. **x divided by 0:** I expect to lean to (0, x). x = 0·0 + x is true, "0 divides x exactly if x = 0" is true, Lean's library says the same, and old programs need it. "Undefined" has a difficulty that must be worked out: a program takes the quotient out with `get`, and `get` of something that is no tuple is `none`. So it is lost after one step, unless every operation hands it on.

## The five programs a mathematician writes first

| | Program | Where a negative number comes in | Where a zero divisor can come in |
|---|---|---|---|
| P1 | **Bézout:** for x, y give g, u, v with xu + yv = g | u or v is nearly always negative | the last step of Euclid, if the test is forgotten |
| P2 | **Two equations in two unknowns** by determinants | ad − bc | determinant 0 |
| P3 | **Whole-number roots of a polynomial:** try each d from −N to N; if d divides the last coefficient, evaluate at d | coefficients, candidates, values | the candidate d = 0 |
| P4 | **Two remainders** (Chinese remainder): x ≡ r mod m, x ≡ s mod n | s − r, and the u of P1 | a modulus 0 |
| P5 | **Mean of a list,** rounded down | the entries | the empty list |

What I expect: P2 is where (0, x) gives a wrong answer silently. x+2y = 3, 2x+4y = 6 has determinant 0 and both numerators 0, so it "gives" x = 0, y = 0 with remainder 0. P3 is where "undefined" or a stop spoils a right program.
