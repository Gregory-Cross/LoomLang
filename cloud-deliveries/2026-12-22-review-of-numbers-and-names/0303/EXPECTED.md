Wed Dec 23 04:54:33 UTC 2026

# 0303 · Expected, written before the author's scripts, predictions and logs were opened

Read so far (SOURCE): REPORT.md, FREEZE.md, HANDOFF.md, PROGRAM.json (through show.py), E3 EDITION.md and REFERENCE.md.
Not blind on two prices: REPORT.md states (51,7) for division by zero, and one example start showed the grant (247,17) for
check(-6,-6,1,0). The second is not used below. The first is call 8. All other prices below were worked out unseen.

## a) What I expect of the proofs
- One shape per integer: true. P(u)=u and N(u)=-u-1 split the integers by sign, and the payload is then forced. P(0) is the only zero.
- Wrong shapes, in full: (1) a natural; (2) a tuple; (3) a case of another choice (option, order, truth, zcmd), so also none;
  (4) zrow.0(v) or zrow.1(v) with v not a natural. I expect the report to speak of (4) alone ("natural-payload cases") and never to list
  (1) to (3) or say what each function answers. Doubtful: whether that is a promise at all.
- Every proof step for add, sub, cmp, neg, size, ladder, nmul, the four sign rows of division: expected true.
- ladder needs step > 0. Every written call gives 1, a divisor compared with 0 first, or y+1. So no endless run, on wrong shapes either.

## Wrong shapes, derived from the program text (bad = not a natural)
Compare, add or sub with a bad operand gives none. An analysis whose subject is not of its choice gives none.
1. fromnat(v) = zrow.0(v) for every v: makes a wrong shape. 2. size(zrow.0(v)) = v, whatever v is.
3. add, sub, mul: often zrow.j(none), a value with the outer tag of an integer, not a plain none.
4. mul(0, P(bad)) = mul(0, N(bad)) = mul(N(bad), 0) = 0, a proper integer; but mul(P(bad), 0) = zrow.0(none). The worst case.
5. cmp(P(bad), N(any)) = greater and cmp(N(any), P(bad)) = less, without looking at a payload.
6. div(a,0) with a = zrow.j(bad) = (0, a). div(P(bad), P(d>0)) = (zrow.0(none), zrow.0(none)).
7. check: answer 1 only when all four are proper integers and the claim is right, for EVERY value (each payload passes a compare
   whose "equal" or "less" is needed). But the refusal is not always 0: check(P(bad),0,0,P(bad)) = none. "1 or 0" is false there.
8. Not of the choice zrow at all: none for every function but fromnat and check (check: 0 by its last rule).

## b) Twelve prices by hand, (W, C), and paid events
Rules of E3-b with a, b operand widths, m the larger, p = bits(2(a+b+2)): p=4 for a+b in 2..5, p=5 for 6..13.
A = a+b+3(m+1)+4p, C width of sum. S = 2a+b+2(m+1)+4p, C width of result. K = a+b+4+4p, and 2m more at equal widths, C 2.
F(v) = h+2, C 2. Pair = h+h+3, C 3. get inside = 2+bits(i). Local, literal, call, entry 1 each.
Wrapper: unary entry, cmd, payload, call = 4 (4 events). Binary 1+1+(1+1+3)*2+1 = 13 (9 events). check 1+1+5+5+6+6+1 = 25 (15 events).
Used: K(1,1)=24 K(2,1)=K(1,2)=23 K(2,2)=28 K(3,1)=24 K(3,2)=K(2,3)=25 K(3,3)=36 K(4,3)=31 (by widths);
A(1,1)=24 A(2,2)=29 A(3,3)=38 A(3,1)=A(1,3)=32 A(1,2)=28 A(3,2)=33; S(1,1)=23 S(2,1)=27 S(3,1)=31 S(2,2)=28 S(3,2)=32 S(3,3)=37.

1. neg(0): 4 + 1 + (2+K11 24) + 1 + F(0) 3 = **35, 4**; events 4+1+3+2 = 10. Value 0.
2. neg(5): 4 + 1 + (2+K31 24) + (2+S31 31) + F(4) 5 = **69, 7** (2+3+2); events 12. Value zrow.1(4).
3. add(3,-4): 13 + 2 + 3 + (2+K22 28) + (2+S22 28) + F(0) 3 = **81, 5** (2+1+2); events 21. Value zrow.1(0).
4. sub(2,5), borrow: 13 + 2 + 3 + (2+K23 25) + (2+S32 32) + (1+S21 27) + F(2) 4 = **111, 8** (2+2+2+2); events 23. Value zrow.1(2).
5. cmp(-2,7): 13 + 2 + 1 + 3 = **19, 2**; events 13. Value order.0.
6. mul(2,-2): 13 + 2 + 3 + mulmix(2,1).
   ladder(2,1,2): L3(2,4,8) = 2+25+2+6 = 35, C 5. L2(2,2,4) = 2+28+1+2+29+2+38+1 = 103, C 9; then L3; then 5+2+28+6+32+2+28+7 = 110, C 9:
   248, C 23. L1 = 2+23+1+2+24+2+29+1 = 84, C 7; then L2; then remainder 0 < 1: 5+2+24+1 = 32, C 2: 364, C 32; events 11+11+6+15+7 = 50.
   nmul(2,2) = 2+23+2+23+4+364+4 = 422, C 36, events 62. mulmix = 2+23+(3+24+1)+422+(1+31)+4 = 511, C 2+2+36+2+2 = 44, events 73.
   Total **529, 44**; events 87. Value zrow.1(3).
7. div(-5,2): 13+2+(2+23)+1+(2+32)+1+1+1 = 78, C 5, events 21. ladder(5,2,1): L3(5,8,4) = 2+31+2+7 = 42, C 5.
   L2(5,4,2) = 2+36+1+2+38+2+29+1 = 111, C 9; L3; 5+2+36+6+28+2+37+6 = 122, C 8: 275, C 22.
   L1 = 2+25+1+2+29+2+24+1 = 86, C 7; L2; 5+2+23+1 = 31, C 2: 392, C 31, events 50. Arguments 5+5+1+1 = 12, events 8.
   divnp(2,1,2) = 2+24+1+4+2+27+3+5 = 68, C 2+2+1+2+3 = 10, events 10. Total **550, 46**; events 89. Value (zrow.1(2), zrow.0(1)).
8. div(-2,0): 13+2+(2+24)+(1+3)+1+5 = **51, 7** (2+2+3); events 18. Value (zrow.0(0), zrow.1(1)).
9. Wrong shape, add(zrow.0(<>), 3): 13+2+2+(1+2+1)+3 = **24, 2**; events 15. Value zrow.0(none).
10. check(7,2,3,1): 25 + (2+23)+1+(2+23)+5 + checkpos(7,2,3,1).
   ladder(3,1,2): L3(3,4,8) = 2+25+2+6 = 35, C 5. L2(3,2,4) = 103, C 9; L3; 5+2+28+6+32+2+28+7 = 110, C 9: 248, C 23.
   L1 = 84, C 7; L2; 5+2+24+6+33+2+23+7 = 102, C 9: 434, C 39, events 11+11+6+15+15 = 58.
   nmul(2,3) = 2+23+2+23+4+434+4 = 492, C 43, events 70. checkpos = 2+23+2+23+(1+2+1)+492+(1+32)+36+1 = 616, C 2+2+43+3+2 = 52, events 84.
   Total 25+56+616 = **697, 56**; events 15+12+84 = 111. Value 1.
11. Wrong shape, check(zrow.0(<>),0,0,zrow.0(<>)): 25+26+26+(2+3) = **82, 4**; events 24. Value none, neither 0 nor 1.
12. Wrong shape, mul(0, zrow.0(<>)): 13+2+(2+1)+(2+24)+1+F(0) 3 = **48, 4**; events 9+2+3+3+1+1 = 19. Value zrow.0(0), a plausible zero.

## d) and e)
- Checker sound and complete on proper integers: expected true, all 16 heads read one by one.
- a=b=n>0 cheaper in W and C, for all n: expected true. Impossible at divisor 0: expected true in essence, since every priced row that takes a
  natural charges at least its width, and heads cannot look at a natural. It needs wide a; it speaks of "every a", not of each small a.
- "Cheaper on expensive regimes" is doubtful: for |q| > 1 the checker runs a ladder as deep as the quotient, like the divider.
- The published formulas: expected exact for proper integers of every size, since each row is a sum over the written sites. No price is given for a
  wrong shape, and the head dispatch of check is left to the author's script, so the report alone does not price check.

## How I will try to break it
Own evaluator of the program text, own shape model written from the list above, Python integers, and the report's formulas retyped; against the
reference evaluator on over 2,000 random calls, at least a third with wrong shapes; every claim (a,b,q,r) in a small box for the checker; a sweep of
the family a=b=n; planted faults for each check.
