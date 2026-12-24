# What becomes shorter, what becomes dearer (paper only)

SOURCE: prior Dot 0629's bound PAGE.md, REPRESENTATIONS.md, COUNTS.log, REPORT.md, EXACT-FORECAST.json, and postimage/gcd-program.json. Its wide witness had 25 complete + 6 one-short runs; wide moved implementation 11928/527, four-product pair 13913/781, Euclid recomputation 1341/81. Those are old actual E4 observations, not a signed run. Its moved and signed pseudocode counts were 8 and 6 body lines respectively, with signed proof 12 nonempty Lean lines vs moved proof 9 (different statements). This card prices the **same mathematical core using already obtained operands**. No call/entry/local/decoding/guard costs silently included in one side but not the other. Signed prices PROPOSED; natural charges from compiler/m2/editions/E3/EDITION.md E3-b (add/sub/compare/form) and final E4 read/EDITION.md E4-b (mul/div). E3 arithmetic p=bits(2(a+b+2)); candidate integer rows p=bits(4(a+b+2)).

## GCD, same witness

Inputs a,b,g naturals, g>=0; two signed coefficients u,v replace s,u,v of moved-side check. With g=0 return yes exactly a=b=0, evidence ignored. Otherwise check remainder of a and b by g is zero, then check a*u+b*v=g. Wrong kind is not evidence of a negative mathematical verdict, and neither is a paid stop. Equality proof: a common divisor d divides both products and sum g; conversely g divides a,b. Existence for correct gcd is Bezout. The two remainder checks require g>0 and therefore work under **both** zero-divisor policies; a skipped guard would not. A fraction with denominator zero remains out of domain in both. Do not transform the zero branch into signed division by zero.

Wide exact input a=2^63+2, b=2^63+1, g=1, u=2^63+2, v=-(2^63+3): both products have 127 magnitude digits and differ by 1. Same mathematical evidence as moved case s=0.
- Natural moved equality core: products twice, then add g to opposite product, then compare. Quotes 4808/127 twice, then 548/127, then 552/2. Sum **10716/383**.
- Signed equality core: 4819/128 twice, signed add of opposite products 985/2 (result 1), compare 27/2. Sum **10650/260**, −66 work and −123 construction. Here a,b,g already Int. Not whole-program cost.
- With Nat a,b,g retained for divisibility, explicit conversions int(a), int(b), int(g) add 230/65 each and 21/2. Sum **11131/392**, +415 work and +9 construction vs natural core. Thus mixed contract removes a branch and coefficient-sign field but candidate tariff does not save both axes on this fixture.
- If all inputs Int and both remainder checks change, each natural division of a 64-bit dividend by 1 costs 526/68, proposed signed one 1189/70. Each zero remainder comparison changes 24/2 to 27/2. Added to all-Int equality change: **+1266 work, −119 construction overall** (not whole-program). Zero guard/validity/control graph excluded from both.
- Capturing old natural witness price and changing signed quote counterfactual doesn't establish cheaper implementation.

## Shelf binary equations and relations

The card's phrase “binary equations of the shelf” does not identify a single file. Compared explicit double and Pell equations, difference and shortest-walk relations, one signed polynomial coefficient equation. Small arithmetic slices, not full shelf rewrites. Natural E4 mul baseline is a primitive paper translation even where shelf actually calls its earlier E3 ladder. Changes to certificate kinds/results need versioned translation/review.

| SOURCE and concrete control | Natural/reference-style primitive core (W/C) | Candidate signed core (W/C) | Delta; size |
|---|---|---|---|
| examples/06-check-a-double/README.md and program.json, check n=2q; q=3,n=6 | add 3+3 29/3, compare 6=6 36/2; total 65/5 | iadd 62/4, icmp 39/2; total 101/6 | +36/+1, 2 primitive expressions each; negative n,q expressible, otherwise no shortening |
| examples/07-exact-difference/README.md/program.json; valid (5,3) | compare 25/2, sub 32/2; 57/4 | isub 68/3, result I(2); 68/3 | +11/−1, 2→1 arithmetic expressions **only if** contract changes to signed difference. For (3,5), old unmatched failure and new I(-2) differ; if preserving old failure retain its guard. |
| examples/09-shortest-walk/program.json, ineq sites s001,s002,s012,s013; a=-3,b=-1,w=2 | ((b+ + a−)+w−)=3, ((a+ + w+)+b−)=3; four natural adds 28/2 each; compare 28/2; total 140/10 | P(b)<=P(a)+w, iadd -3+2 62/2 then icmp -1,-1 27/2; total 89/4 | −51/−6; 5→2 arithmetic expressions, also avoid six pair-field reads (not counted). Keep S,T closure/path conditions. |
| examples/10-pell-least-solution/README.md, d=2,x=3,y=2; equation only | p=x*x 56/4, q=y*y 56/3, t=d*q 63/4, t+1 36/4, compare 40/2; 251/17 | products 67/5,67/4,74/5, isub 84/2 then icmp 27/2; 319/18 | +68/+1, 5→5 primitive expressions; one equation can state -1 branch too. Actual minimality checker needs continued fraction/parity proof; replacing equation isn't replacing certificate. |
| examples/12-irreducible-polynomial/program.json, add and mixed; one coefficient 3+(-4), negative row payload 3 | mixed compares 3=3 28/2, magnitude-index sub 3−3 28/1, zrow.1(0) formation 3/2; 59/5 | iadd I(3),I(-4) 68/2; I(-1); 68/2 | +9/−3; 3→1 operations, sign branch dispatch/reads excluded; add has 22 and mixed 18 written sites before proposed collapse to a primitive plus operand reads. Modular polynomial needs residue checks. |

INFERENCE: shortest-walk relation is clearest local structural gain. Full program acceptance, source reduction, exact total W/C for shelf starts and rewritten Lean bridge NOT RUN. Existing shelf behavior needs representation/result mapping, not substitution of new Int text for old output.

## Three programs separating implicit promotion

PROPOSED notation with operands already obtained, distinguishing type behavior from resource interruption. Same integer row quote on successful promotion only after charged conversion.

1. iadd(N(2), I(-3)): explicit policy returns none, 6/0 (h's 2+3+1). Explicit spelling iadd(int(N(2)), I(-3)) returns I(-1), int 28/3, iadd 62/2 = 90/5, excluding reads. Automatic promotion must select and pay conversion for that answer and charge. At grant 6/0 the wrong-kind result and promoted paid stop differ.
2. sub(N(2), N(5)) returns N(0), while isub(int(N(2)),int(N(5))) returns I(-3). “All arithmetic promotes” changes old program's result. Existing natural sub 31/1; explicit signed conversions 28/3, 31/4, isub 68/3 =127/10. Typed calls retain distinction even if Int and Nat share a holding.
3. nat(iadd(I(-2),I(1))) returns none: signed add 61/2, then negative Int-to-Nat 3/0, total 64/2 plus child reads. Implicit narrowing clamping negatives would return N(0), altering index/control flow. Conversely nat(I(0)) constructs N(0) at 19/1, different from free representation cast.

PROPOSED: explicit direction and no implicit narrowing initially; retain natural rows and try typed/overloaded notation later with exact elaboration, paid conversions and identity evidence.
