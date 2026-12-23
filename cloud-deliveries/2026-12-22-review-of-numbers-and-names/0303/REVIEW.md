# 0303 · Integers as two rows of naturals: review

**PASS WITH NITS.** Reviewed: commit 9b032cf36734402b0066fe6e42cef836c56a6253, `PROGRAM.json` and `REPORT.md` in its one delivery folder.
On proper integers no fault was found in the program, the proofs, the prices or the checker. The report's gap is outside them: it does not say
what the functions do with other values, and some of them answer a wrong value with a sound-looking integer or order.

**Usable for** exact integers in E3 programs whose inputs are known to be proper (zrow.j(natural)): from-natural, negate, size, add, subtract,
compare, multiply, divide with remainder, and the check of a claimed division. The price formulas may be used as exact prices there.
**Not usable** on values nobody has checked, except `check`, whose 1 can be trusted for every value.

## Correct first
1. REPORT.md line 17 names one kind of wrong shape ("not every arbitrary evaluator value whose outer tag happens to be zrow"). Complete list: a
   natural; a tuple; a case of any other choice, none among them; zrow.j(v) with v not a natural. PROPOSED text to add after that sentence:
   "On other values nothing is promised, and the answer may look right", with the table below. Before the library is used on unverified
   values, add a guard or keep such values out.
2. REPORT.md line 88, "Result is natural 1 for acceptance and 0 for refusal": holds on proper integers only. Right: "1 only for a right claim of four
   proper integers, whatever the values; on other values the refusal is 0 or none". Example: check(P(⟨⟩),0,0,P(⟨⟩)) = none.
3. Smaller. HANDOFF.md line 1, "Exact cheaper regime proved for all a=b>0": a proved family, not the exact regime (see d). REPORT.md line 145 leaves the
   head dispatch of `check` to a script, so the report alone does not price `check`. The definition `sign` is called from nowhere.

## a) Proofs, step by step (SOURCE: program text; own runs)
| Step | Holds |
|---|---|
| P(u)=u, N(u)=-u-1: disjoint, together all integers, payload forced; P(0) the only zero | yes: exactly one shape per integer |
| neg, size, add, sub, cmp: every row and each borrow (x>y, x=y, x<y) | yes; each subtraction is taken where it cannot be cut off at zero |
| ladder(n,d,w) = (w·floor(n/d), n mod d) for d>0; it ends; depth floor(log2(n/d))+2 | yes; every written call has d>0, on wrong shapes too |
| nmul = ab through ladder(b,1,a); mul in four sign rows; zero in the mixed row | yes |
| div: four sign rows, 0<=r<abs(b), uniqueness; b=0 gives (0,a) | yes |
| check: 16 heads and the last one | yes, each head read; rows 1, 2, 3, 5, 7, 8, 11, 13, 14, 15 can only be false claims |
| the family a=b=n>0; no uniform saving at b=0 | yes, see d |

## b) Prices by hand: 12 of 12 right (`EXPECTED.md`, `hand.out`)
Value, W, C and paid events agree with the reference evaluator, among them neg(0) (35,4), sub(2,5) with borrow (111,8), mul(2,-2) (529,44), div(-5,2) (550,46),
check(7,2,3,1) (697,56) and three wrong shapes. The report's formulas agree on all nine proper ones. Not blind: division by zero (51,7), which the report states.
At the exact grant 7 calls return; one short in W or in C each stops on that axis (`extra.out`).

## c) Functions against Python integers and a shape model (`calls.out`, `shapes.out`)
SOURCE: 4,000 random calls (3,440 distinct; 2,197 proper, 1,803 with wrong shapes; numbers to 140 bits) and 4,528 systematic ones: 0 differ from the model
written from the program text. Planted faults in the model, the formula and twice in the program each made calls differ (2, 11, 2, 12 of 1,500).
The report promises nothing on wrong shapes, so no promise is broken. What happens (bad = not a natural):

| Function | Wrong shape accepted silently | Answer |
|---|---|---|
| **mul** | (0, P(bad)), (0, N(bad)), (N(bad), 0) | **the integer 0**; yet mul(P(bad), 0) = P(none) |
| **size** | P(v) | v itself: size(P(-4)) = -4, an integer below zero |
| fromnat | any v | P(v): fromnat(-4) = P(-4), a wrong shape; with size above, both steps are silent |
| **cmp** | (P(bad), N(any)), (N(any), P(bad)), also with the bad one in the N | "greater", "less"; no payload is looked at |
| div | (a, 0) with a = zrow.j(bad) | (0, a) |
| add, sub, mul, neg, div | other bad payloads | none, or zrow.j(none), or a pair with these inside: the outer tag is that of an integer |
| check | none found; in all 3,840 wrong quadruples of 8 values no 1 | 0, or none in 509 of them |

INFERENCE: check never answers 1 on a wrong shape. On each path to 1 every payload has passed a compare that only naturals pass.
PROPOSED remedy: a guard of two small ruled definitions (zrow.j(x), then "is compare(x,0) an order"). It answered 1 or 0 rightly on 19 values, for (31,2) on
small numbers with entry and call, more with the width; a planted gap gave 3 wrong answers (`extra.py`). Not reviewed by anyone else.

## d) The division checker (`checker.out`)
- Sound and complete: by reading, for all sizes. By runs: all 28,561 claims with numbers to 6 (own evaluator) and all 2,401 to 3 (reference): 1 exactly
  on the right ones. Planted (range test reversed in one head): 9 right claims refused, 3 false ones accepted.
- "Strictly cheaper on a family": right. For a=b=n>0 the C saving is always 16, and W at least 19 by the report's bound; the least seen is 86 on 20,314 values
  up to 4,096 bits. The two published sums D and V equal the recurrences there.
- "Not universally cheaper": right. With numbers to 6 it is cheaper in 36 of 169.
- "Impossible for zero divisor": right, for W and as an argument about wide a. Every row that takes a natural charges at least its width, heads do not
  see naturals, and division costs 51 there. It says nothing on a of few bits. In C this checker is cheaper even there (6 against 7).
- Better than the report claims (SOURCE by the formulas, 400 random valid claims per row, b of 128 bits): the middle W is 0.73 to 0.87 of the division for |q| near 2^16, 2^64 and
  2^200, but C is mostly not lower. For q=0 it costs 1.2 to 1.4 times as much. So it saves some work, never an order of magnitude in these runs. My own
  expectation in EXPECTED.md, that it would not pay on large quotients, was wrong.

## e) The formulas
Exact, not only for the sizes tried. SOURCE: retyped from the report, they give the reference's price on all 2,197 proper random calls and the own evaluator's on all 29,439
calls with numbers to 6; there every site that a proper integer can reach was reached (the other 248 of 938 lie in arms such as "x<0", in `sign` or in
the last head). The author's 1,270 predictions agree too, events included. INFERENCE for all sizes: each formula lists the written sites of its branch, with the E3-b
prices at the same values. The dispatch of `check` was filled in by the reviewer (item 3). No formula covers a wrong shape.

## Worth knowing
`mul` climbs along its second operand (for opposite signs, the negative one). mul(3, 2^127) costs (139537,17552), mul(2^127, 3) costs (3521,549), both on the
reference evaluator. PROPOSED: compare first and climb along the smaller. The report does not mention it.
The author's panel holds no wrong shape, and its record names planted false claims but no planted fault in program or formulas.

## Open, and NOT RUN
The table against 0260 (its data are not in this repository); the author's first checker version; compiled programs; linked-exact; any operand above 140 bits on
the reference evaluator. The author's scripts were read, not run. Reference evaluator only, one machine.
Runs: `hand.py`, `calls.py`, `shapes.py`, `checker.py`, `extra.py` with `lib.py`; `show.py` prints the program as text.
