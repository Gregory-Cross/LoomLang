# What an edition with multiplication, division and bitwise operations must settle

INFERENCE, written before the draft and the two Dot results were opened. Only DESIGN.md, docs/spec/evaluator and compiler/m2/editions/E3 had been read. "Width" is the number of binary digits, with width 1 for zero. a and b are the widths of the left and right number, m the larger, p = bits(2(a+b+2)), K = max(1,a-b+1), L = min(a,b).

## A. Rules I expect to be copied unchanged from the pages

| Operation | Work | Construction | Digits read at the quote |
|---|---|---|---|
| mul | a+b+R+8p+2(ab+R), R=a+b | bits(xy) | none |
| divmod, divisor zero | a+b+4 | 3 | none |
| divmod, 0 < divisor, a<b | a+b+R+8p+2R, R=3+K+L | a+4, known from widths | none |
| divmod, 0 < divisor, a>=b | a+b+R+(b+1+8p)+8a(b+1)+2R | 3+bits(q)+bits(r) | none |
| and, or, xor | a+b+R+4p+2(m+1), R=min(a,b), m, m | bits of the result | none |
| shift left | a+b+R+4bits(2(R+2))+(b+1)+R, R=a+2^b-1 | 1 if x=0, else a+n | none |
| shift right | a+b+R+4bits(2(a+2))+[b<=bits(a)]b+R, R=max(1,a-L_b) | max(1,a-n) | none |
| any, on another kind | h(x)+h(y)+1 | 0, the admitted none | none |

Checks: work first; then, where the page has a size pass, the pass under a work hold; then construction; then the full hold, staging and commit.

## B. Places where the pages alone do not settle an edition

1. **The zero test.** The divmod page classifies a width-one divisor by comparing its identity with the canonical zero, without reading a digit. E3 calls a computed zero ["formed",k] when no zero was in the pool, and the decision "value k" gives every computed zero a number. So the *name* cannot carry the test. An edition must say what does. Smallest case: divmod(5, sub(1,1)) with no zero in the pool.
2. **The quotient slot for a zero divisor.** The page selects the canonical zero at no construction. An edition must say how that slot is printed when no zero was admitted: divmod(5, sub(1,1)) again, and what happens to the count of formed values.
3. **Several values formed at one commit.** divmod forms q, r and the tuple. E3 forms one value per commit. The order of the three numbers must be fixed. Smallest case: divmod(7,2). It is needed even when q = r in content (divmod(4,3) gives 1,1), and when r has the content of the dividend (divmod(1,2)).
4. **The digits read.** E3 records digit accesses. The mul, divmod, and shift pages leave the order open in places (the shift page says so for the amount). Either the record lists reads in one fixed order, or as ranges, or not at all. Early stopping of the bitwise size pass makes the range depend on the value.
5. **Width sets on a work refusal.** mul: {1,m} or {a+b-1,a+b}. divmod: {a+4} for b=1, else [5,R]. AND, XOR as on the page. The left shift needs "one point and one interval", for which E3 has no written form: shift-left(1, n) with a refused work invoice.
6. **The left-shift certificate.** For b >= bits(W)+2 there is no numeric invoice. E3's record always has a number there. Smallest case: W small, shift-left(1, 2^k).
7. **The operand screen.** E3 lists Add, Sub, Compare, get and length as primitives whose operands may not be a bare analysis. The list must grow by all seven.
8. **A result that is a tuple.** get(divmod(7,2),0) must work, and divmod(7,2) as an operand of add takes the wrong-kind row with contribution one.
9. **Host interruptions** at before-quote, hold and commit, for each new event, the commit case with three new values.
10. **Self application** (one reference in both positions), and release order of the operands.

## C. What I expect about prices

- mul: one pass visits every one of the ab digit pairs once and at most a+b columns. So 2(ab+R) should cover two passes exactly, with nothing to spare except in the reservations. The price should then be tight for large widths.
- divmod as on the page: the first b-1 rounds of the rolling remainder never subtract, so the price is too high by a factor near a/K when the widths are close. A cheaper price follows from the page's own inequality: load the top b-1 digits while the buffer is cleared (at most b+1 actions), then do K rounds. One pass costs at most B+K(3B+1)+L+3 with B=b+1, and B+K(3B+1) <= 4KB+1 because (K-1)(B-1) >= 0. So **8K(b+1)** in place of 8a(b+1) is covered by the same proof, for every a >= b, not only for close widths. It is never larger, since K <= a. I expect any good proposal to be this or better.
- The multiplier 8 in the division row must be read as "actions of the stated method". Nothing in it is a machine cost.
- The reservation is a price only. It must not depend on 32 or 64 bit limbs.

## D. What a careful C text must show

Quotient digit estimate at most two too large, the add-back case, a top limb of all ones, shift count zero in normalisation (a shift by 64 is undefined), dividend shorter than divisor, aliasing of operands and result, zero as a normalised value, and size arithmetic that cannot wrap.

## E. What "value k" should already settle

A computed zero is value k like any other, so "one fixed name for zero" is settled for computed zeros. What can remain is only the zero nobody computed: the quotient slot in divmod(n,0), and a zero in the pool.
