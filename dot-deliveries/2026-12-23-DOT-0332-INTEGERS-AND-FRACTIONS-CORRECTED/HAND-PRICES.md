# Ten hand prices — sealed before model/native reveal

SOURCE: E3/EDITION.md E3-b; old 0303 REPORT §4 and 0310 REPORT §§5–6. For positive funded events R=(1,0), K(x,y)=(β(x)+β(y)+4+4β(2(β(x)+β(y)+2))+2max(β(x),β(y)) if equal widths (omit final term otherwise), 2). Use β(0)=1; arithmetic A/S and formations F,T as in 0303's exact width equations. K(0,0)=K(1,1)=(24,2), K(0,1)=(24,2), K(2,0)=K(3,0)=(23,2), K(2,2)=K(2,3)=(28,2). F widths = β+2,2; case carrying compound has F=(3,2); T(1,1)=(5,3).

INFERENCE: integer natural flag body 4R+K(x,0): read x, literal zero, comparison, call order recognizer and literal return. Integer flag body adds 2R (payload read + call). Checking each flag against 1 pays 3R+K(1,1) in addition (argument read + call + literal 1, then comparison). Thus J_nat(0)=(55,4); J_int(zrow.j(0))=(57,4); J_int(P(2))=J_int(P(3))=(56,4). Non-tuple or foreign choice uses recognizer's fallback, not a successful flag. Multivariate strict command envelope n uses length then compare to n, called order-equality head, then another compare of flag to 1. Cost H(n)=5R+(1+β(n),β(n))+K(n,n)+K(1,1). H(2)=(60,6); H(4)=(69,7); H(5/6)=(69,7). Unary original wrapper 4R, binary 13R; both remain. The ruled integer checker adds four argument reads and call (5R) on valid shape path before old head equations.

| ID | Source path, independently expanded | W,C |
|---|---|---:|
| H01 integer fromnat(0) | 4R+J_nat(0)+R+F(0) = 4+55+1+3 | 63,6 |
| H02 integer neg(0) | 4R+J_int(P0)+R+2R+K(0,0)+R+F(0) = 4+57+1+2+24+1+3 | 92,8 |
| H03 integer size(-1) | decode N(0), 4R+J_int(N0)+3R+A(0,1) = 4+57+3+24 | 88,5 |
| H04 integer cmp(0,-1) | 13R+H(2)+J_int(P0)+J_int(N0)+3R+(3,2) = 13+60+57+57+3+3 | 193,16 |
| H05 integer mul(0,3) | 13R+H(2)+57,4+56,4+5R+(2R+K(0,0)+R)+F(0) = 13+60+57+56+5+27+3 | 221,18 |
| H06 integer mul(2,3) | 13R+H(2)+2J_int(P2/P3)+5R+M_new(2,3)+F(6); see derivation | 647,54 |
| H07 fraction fromint(0) | 9R + (2R+7R+K(0,0)) + K(1,1)+T(1,1)+F(compound) =9+33+24+5+3 | 74,9 |
| H08 fraction fromint(raw natural 0) | wrapper4R + read+call+fallback literal 3R + literal1 + K(0,1) + empty literal + qout.2 formation =4+3+1+24+1+3 | 36,4 |
| H09 fraction gcd(0,0) | H(2)+22R+2(7R+K(0,0))+2K(1,1)+(2R+K(0,0)+R)=60+22+62+48+27 | 219,16 |
| H10 fraction read(raw P(0)/2) | existing rawstat cost below, then q_normal and wrapping; no envelope (unary) or products | 306,25 |

H06 detailed hand ladder. New M first compares both to zero: 4R+K(2,0)+K(3,0)=(50,4), then 2R+K(2,3)=(30,2). Climb along 2 with weight 3. Bottom ladder(2,4,12) pays 2R+K(4,2)+2R+T(β0,β2)=(35,5). At step2 carry weight6: 2R+K(2,2)=30,2; append 13R+A(2,2)=(29,3)+A(6,6)=(38,4)+bottom(35,5)+K(2,2)=(28,2) → (173,16). Remainder2 admits step: 8R+A(0,6)=(32,3)+S(2,2)=(28,1)+T(β6,β0)=(7,3) → (248,23). At step1 weight3: 2R+K(1,2)=(25,2), 13R+A(1,1)=(24,2)+A(3,3)=(29,3)+child(248,23)+K(1,0)=(24,2), remainder0 skips step with R → (364,32). M_new=(50,4)+(30,2)+8R+(364,32)=(452,38). Body mul=5R+M+F6=(462,40). Full =13R+H2+(56,4)+(56,4)+(462,40)=(647,54). Integer output P(6).

H10 detailed rawstatus hand expansion: length/pair shape and numerator/denominator checks as in 0310 price recurrence, cost
4R+(3,2)+(4R+K(2,2))+K(1,1)+10R+3R+(2R+7R+K(0,0))+K(1,1)+3R+(7R+K(2,2))+K(1,1)+3R+K(2,0)=(221,16).
q_red sees magnitude0: 4R+size-body(0)=2R+K(0,0)+2R+T(1,1)=(37,5). q_normal adds11R=(48,5). Total 10R+(221,16)+K(0,0)+(48,5)+F(compound)=(306,25). Output qout.0((P(0),1)).

No graph evaluation or timing used for these ten totals. Each source path is a finite hand expansion, not a claim of a new primitive tariff.
