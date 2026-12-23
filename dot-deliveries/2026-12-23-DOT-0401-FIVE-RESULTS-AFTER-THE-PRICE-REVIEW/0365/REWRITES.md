# Three full program counterfactuals, hand arithmetic of the proposed tariff

PROPOSED: not admitted E3. Multiply primitive row from DESIGN §15.12: a=bits(x),b=bits(y),p=bits(2(a+b+2)); W=a+b+R+T+2(ab+R)=4(a+b)+8p+2ab; R=a+b,T=8p; C=bits(xy). Operand evaluations are unchanged. The paid ordinary call and its body disappear, replaced by one primitive. This changes occurrence IDs, construction names, grants and record prefix; preserve only complete funded mathematical answer, not exact replay. The following is hand recombination of individually modeled existing subtrees and arithmetic tariff, independently checked by direct multiplication on each input pair.

## 0353/positive-2
Pell plus solution d=2. Rewritten checker: validate same floor, period complete quotients and convergents; at each square/product use natural multiply, preserve floor inequalities, parity, norm and pair checks. Accepted pell.0; original d=2, x=3,y=2. A separate library layer no longer implements mul/ladder here.

|x|y|count|old W,C,E each|new W,C,E each|
|--:|--:|--:|---|---|
|1|0|1|(54, 4, 8)|(42, 1, 1)|
|1|1|9|(290, 24, 48)|(42, 1, 1)|
|2|1|1|(298, 26, 48)|(48, 2, 1)|
|2|2|1|(453, 38, 66)|(56, 3, 1)|
|3|1|1|(298, 26, 48)|(48, 2, 1)|

Hand total: old [5445, 433, 879], remove [3713, 310, 602], add [572, 17, 13] = [2304, 140, 290] W,C,E.

## 0354/P07
SNF matrix P07. Rewritten checker verifies shape; UA=B, BV=D, UUi=I,VVi=I, diagonal/nonnegative/divisibility, each dot product using signed multiplication wrapper with natural nmul replaced by multiply; retain sign/carrier offsets, additive sum and quotient evidence. Return truth positive; no changed certificate.

|x|y|count|old W,C,E each|new W,C,E each|
|--:|--:|--:|---|---|
|0|0|2|(28, 2, 5)|(42, 1, 1)|
|0|1|3|(28, 2, 5)|(42, 1, 1)|
|0|2|4|(28, 2, 5)|(48, 1, 1)|
|1|0|3|(54, 4, 8)|(42, 1, 1)|
|1|1|6|(290, 24, 48)|(42, 1, 1)|
|1|2|2|(298, 26, 48)|(48, 2, 1)|
|2|0|3|(53, 4, 8)|(48, 1, 1)|
|2|1|4|(298, 26, 48)|(48, 2, 1)|

Hand total: old [21406, 1580, 4349], remove [4101, 342, 669], add [1212, 33, 27] = [18517, 1271, 3707] W,C,E.

## 0361/harmonic
Harmonic H4: loop raw fraction sum with canonical signed numerators; new product row for each natural cross multiplication; preserve raw accumulation and final reduction. Mathematical pseudo: s=0/1; for k=1..4, s=(s.num*k+s.den)/(s.den*k); normalize once by verified gcd and qout.0(25/12). Signed core remains guarded as in bound program.

|x|y|count|old W,C,E each|new W,C,E each|
|--:|--:|--:|---|---|
|0|1|1|(28, 2, 5)|(42, 1, 1)|
|1|1|3|(290, 24, 48)|(42, 1, 1)|
|1|2|3|(298, 26, 48)|(48, 2, 1)|
|1|6|1|(314, 28, 48)|(54, 3, 1)|
|2|3|1|(453, 38, 66)|(56, 3, 1)|
|3|3|1|(524, 46, 74)|(56, 4, 1)|
|6|4|1|(674, 56, 84)|(82, 5, 1)|
|11|4|1|(690, 60, 84)|(92, 6, 1)|

Hand total: old [8678, 759, 1284], remove [4447, 380, 649], add [652, 31, 12] = [4883, 410, 647] W,C,E.

Example (1,1): widths1,1, p=bits(8)=4; W=8+32+2=42, C=1; (2,2) widths2,2 p=bits(12)=4; W=16+32+8=56,C=3. Each displayed group just multiplies these prices by count and adds. Original paid subtree includes old call and no caller-operand cost. Same model W totals before rewrite, complete 40/40. All other arithmetic in original unchanged. 462 replacements remove 244234 W/23085 C/29135 E, add35976 W/2251 C/462 E. NOT RUN native extension, compiler, cuts, resource correctness, proof of tariff adequacy.
